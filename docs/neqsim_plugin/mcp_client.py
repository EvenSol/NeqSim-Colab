"""Small client for the NeqSim MCP server: one Java process, many calls.

The server is the runner JAR that the NeqSim plugin downloads and checks. Set
NEQSIM_MCP_JAR to use another trusted JAR, for example one built from master.
"""
import json
import os
import queue
import subprocess
import threading
import time
from pathlib import Path

DEFAULT_JAR = Path.home() / ".cache/neqsim-session/neqsim-mcp-server-3.32.0-runner.jar"


class NeqSimServer:
    """Start the server, call its tools and stop it: ``with NeqSimServer() as neqsim``."""

    def __init__(self, jar=None):
        jar = Path(jar or os.environ.get("NEQSIM_MCP_JAR", DEFAULT_JAR))
        if not jar.exists():
            raise SystemExit(f"NeqSim runner not found: {jar}. Run any plugin calculation once to download it.")
        # Java prints a notice for these variables, which would mix with the protocol.
        env = {k: v for k, v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS")}
        # The stdio profile keeps the server off port 8080, so two servers can run at once.
        command = ["java", "-Dquarkus.profile=stdio", "-Dquarkus.http.port=0", "-jar", str(jar)]
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL, text=True, env=env)
        self.replies = queue.Queue()
        self.last_id = 0
        threading.Thread(target=self._read_replies, daemon=True).start()
        client = {"name": "neqsim-gallery", "version": "1"}
        info = self._request("initialize", {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": client})
        self.server_info = info["result"].get("serverInfo", {})
        self._send({"jsonrpc": "2.0", "method": "notifications/initialized"})

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.process.stdin.close()
        self.process.terminate()
        self.process.wait(timeout=10)

    def _read_replies(self):
        for line in self.process.stdout:
            try:
                self.replies.put(json.loads(line))
            except json.JSONDecodeError:
                pass  # a log line, not a protocol message

    def _send(self, message):
        self.process.stdin.write(json.dumps(message) + "\n")
        self.process.stdin.flush()

    def _request(self, method, params, timeout=180):
        self.last_id += 1
        self._send({"jsonrpc": "2.0", "id": self.last_id, "method": method, "params": params})
        end = time.time() + timeout
        while True:
            reply = self.replies.get(timeout=max(0.1, end - time.time()))
            if reply.get("id") == self.last_id:
                return reply

    def call(self, tool, arguments, timeout=180):
        """Return the ``data`` part of a reply. Raise if the calculation did not pass."""
        reply = self._request("tools/call", {"name": tool, "arguments": arguments}, timeout)
        if "error" in reply:
            raise RuntimeError(f"{tool}: {reply['error']}")
        body = json.loads("".join(part.get("text", "") for part in reply["result"]["content"]))
        # Check both fields: 3.32.0 can say "success" while the quality gate says "failed".
        verdict = body.get("qualityGate", {}).get("verdict")
        if body.get("status") != "success" or verdict == "failed":
            raise RuntimeError(f"{tool}: status {body.get('status')}, quality gate {verdict}: {body.get('errors')}")
        return body.get("data") or body
