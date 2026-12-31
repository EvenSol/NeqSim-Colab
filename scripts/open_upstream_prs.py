"""Open pull requests in the equinor NeqSim repositories from finished fix branches in the forks.

The hourly issue task pushes each finished fix to a fork as one commit whose message is the
complete pull request title and description. It has no access to the equinor repositories, so
this script, run by .github/workflows/open-upstream-prs.yml, opens the pull requests instead.

For every fork branch named fix/colab-*:

1. Compare its commit with all pull request heads in the upstream repository. This is one
   "git ls-remote" and removes nearly every branch, because old branches already had a PR.
2. Fetch the remaining branches and check that they are finished: exactly one commit on top of
   upstream, a real description, and a change that upstream does not already have.
3. Ask the GitHub API whether the branch had a PR with an older commit. If not, open one.

Unsuitable branches are listed with the reason and never changed. Git reads public
repositories without a login. The token is used only for the API calls.

Usage: python scripts/open_upstream_prs.py [--open] [--limit N]
Without --open nothing is created. The token is read from UPSTREAM_PR_TOKEN.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

FORK_OWNER = "EvenSol"
UPSTREAM_OWNER = "equinor"
BASE_BRANCHES = {
    "neqsim": "master",
    "neqsim-plugins": "main",
    "neqsim-community-agents": "main",
    "neqsim-community-skills": "main",
}
BRANCH_PREFIX = "fix/colab-"
# The task writes several sections. Anything shorter is a claim or a work-in-progress message.
MIN_DESCRIPTION_LENGTH = 200
MAX_DESCRIPTION_LENGTH = 60000  # GitHub refuses bodies above 65536 characters.
TRAILER = re.compile(r"^(Co-Authored-By|Claude-Session|Signed-off-by):", re.IGNORECASE)


class ApiError(Exception):
    """A GitHub API call was refused."""


def git(*arguments, cwd=None, allowed=(0,)):
    """Run git and return (exit code, output). Exit codes outside ``allowed`` raise an error."""
    result = subprocess.run(["git", *arguments], cwd=cwd, capture_output=True, text=True)
    if result.returncode not in allowed:
        raise RuntimeError(f"git {arguments[0]} failed: {result.stderr.strip()}")
    return result.returncode, result.stdout.strip()


def repository_url(owner, repository):
    return f"https://github.com/{owner}/{repository}"


def list_refs(url, pattern):
    """Return {ref name: commit} for the refs that match ``pattern``."""
    _, output = git("ls-remote", url, pattern)
    return {name: commit for commit, name in (line.split("\t") for line in output.splitlines())}


def split_message(message):
    """Split a commit message into title and description, without the trailer lines at the end."""
    title, _, body = message.strip().partition("\n")
    lines = body.strip().splitlines()
    while lines and (not lines[-1].strip() or TRAILER.match(lines[-1])):
        lines.pop()
    return title.strip(), "\n".join(lines).strip()


def check_branch(clone, branch):
    """Return (title, description, None) for a finished branch, else (None, None, reason)."""
    remote_branch = f"fork/{branch}"
    code, _ = git("merge-base", "upstream-base", remote_branch, cwd=clone, allowed=(0, 1))
    if code:
        return None, None, "no common history with upstream"
    _, count = git("rev-list", "--count", f"upstream-base..{remote_branch}", cwd=clone)
    if count == "0":
        return None, None, "upstream already has this change"
    if count != "1":
        return None, None, f"has {count} commits on top of upstream, expected 1"
    _, message = git("log", "-1", "--format=%B", remote_branch, cwd=clone)
    title, description = split_message(message)
    if len(description) < MIN_DESCRIPTION_LENGTH:
        return None, None, "commit message has no complete description"
    # Merge in memory. The merged tree equals upstream when the change is already there, also if
    # it got there through another branch. Exit code 1 means conflicts.
    code, output = git(
        "merge-tree", "--write-tree", "upstream-base", remote_branch, cwd=clone, allowed=(0, 1)
    )
    if code:
        return None, None, "conflicts with upstream"
    _, upstream_tree = git("rev-parse", "upstream-base^{tree}", cwd=clone)
    if output.splitlines()[0] == upstream_tree:
        return None, None, "upstream already has this change"
    return title, description[:MAX_DESCRIPTION_LENGTH], None


def call_api(token, path, payload=None):
    """GET ``path``, or POST ``payload`` to it, and return the decoded JSON answer."""
    request = urllib.request.Request(
        "https://api.github.com" + path,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "neqsim-upstream-prs",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        details = error.read().decode(errors="replace")[:500]
        raise ApiError(f"HTTP {error.code} for {path.split('?')[0]}: {details}") from error


def had_pull_request(token, repository, branch):
    """True if the branch ever had an upstream PR. A PR that was closed is not opened again."""
    head = urllib.parse.quote(f"{FORK_OWNER}:{branch}", safe="")
    path = f"/repos/{UPSTREAM_OWNER}/{repository}/pulls?state=all&head={head}"
    return bool(call_api(token, path))


def open_pull_request(token, repository, branch, title, description):
    payload = {
        "title": title,
        "body": description,
        "head": f"{FORK_OWNER}:{branch}",
        "base": BASE_BRANCHES[repository],
        "maintainer_can_modify": True,
    }
    return call_api(token, f"/repos/{UPSTREAM_OWNER}/{repository}/pulls", payload)["html_url"]


def find_finished_branches(repository, folder):
    """Return ([(branch, title, description)], [(branch, reason)]) for branches without a PR."""
    fork = repository_url(FORK_OWNER, repository)
    upstream = repository_url(UPSTREAM_OWNER, repository)
    refs = list_refs(fork, f"refs/heads/{BRANCH_PREFIX}*")
    proposed = set(list_refs(upstream, "refs/pull/*/head").values())
    branches = sorted(
        ref.removeprefix("refs/heads/") for ref, commit in refs.items() if commit not in proposed
    )
    if not branches:
        return [], []

    clone = os.path.join(folder, repository)
    # Upstream history without file contents. Git downloads the few files that the merge check
    # needs from upstream, so the files that are new in the branches must come with the branches.
    git("clone", "--quiet", "--bare", "--filter=blob:none", "--single-branch",
        "--branch", BASE_BRANCHES[repository], upstream, clone)
    git("branch", "upstream-base", BASE_BRANCHES[repository], cwd=clone)
    git("fetch", "--quiet", "--no-filter", fork,
        *(f"+refs/heads/{branch}:refs/heads/fork/{branch}" for branch in branches), cwd=clone)

    finished, skipped = [], []
    for branch in branches:
        title, description, reason = check_branch(clone, branch)
        if reason:
            skipped.append((branch, reason))
        else:
            finished.append((branch, title, description))
    return finished, skipped


def process_repository(repository, folder, token, create, limit):
    """Handle one repository and return the number of pull requests opened (or found, if not create)."""
    finished, skipped = find_finished_branches(repository, folder)
    print(f"\n### {repository}\n")
    opened = 0
    for branch, title, description in finished:
        if token and had_pull_request(token, repository, branch):
            skipped.append((branch, "already had an upstream PR"))
        elif opened >= limit:
            skipped.append((branch, "waits for the next run (limit reached)"))
        elif create:
            url = open_pull_request(token, repository, branch, title, description)
            print(f"- Opened {url} from `{branch}`: {title}", flush=True)
            opened += 1
            time.sleep(2)  # GitHub asks for a pause between requests that create content.
        else:
            print(f"- Would open `{branch}`: {title}")
            opened += 1
    for branch, reason in skipped:
        print(f"- Skipped `{branch}`: {reason}")
    if not finished and not skipped:
        print("- Nothing to open")
    return opened


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--open", action="store_true", help="open the PRs, not only list them")
    parser.add_argument("--limit", type=int, default=5, help="most PRs to open in one run")
    options = parser.parse_args()
    token = os.environ.get("UPSTREAM_PR_TOKEN", "")
    if options.open and not token:
        sys.exit("The secret UPSTREAM_PR_TOKEN is missing.")

    remaining, failed = options.limit, False
    with tempfile.TemporaryDirectory() as folder:
        for repository in BASE_BRANCHES:
            try:
                remaining -= process_repository(
                    repository, folder, token, options.open, remaining
                )
            except (ApiError, RuntimeError, OSError) as error:
                # One refused repository must not stop the others, but the run is marked failed.
                failed = True
                print(f"- Failed for {repository}: {error}", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
