"""The live DataHub tests never write to a server that is not a quickstart.

The ONE behavior each test locks: tests/test_integration_roundtrip.py runs only
against a server the caller named AND that identifies itself as a DataHub
quickstart. Anything else is a skip, decided by reads alone. Each test runs the
real live file in its own pytest process against a stand-in on a free port.
"""
import json
import os
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


@pytest.fixture
def stand_in():
    """Start a server on 127.0.0.1 that is healthy and serves `config` (404
    when None). Yields a starter returning its URL and its request log."""
    servers = []

    def start(config):
        seen = []

        class Handler(BaseHTTPRequestHandler):
            def _answer(self):
                self.rfile.read(int(self.headers.get("Content-Length") or 0))
                seen.append((self.command, self.path))
                body = {"/health": {"status": "ok"}, "/config": config}.get(self.path)
                payload = json.dumps(body).encode()
                self.send_response(404 if body is None else 200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = _answer

            def log_message(self, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        servers.append(server)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        return f"http://127.0.0.1:{server.server_address[1]}", seen

    yield start
    for server in servers:
        server.shutdown()
        server.server_close()


def _run_live_file(gms, *args):
    env = {k: v for k, v in os.environ.items() if k != "NOTARY_LIVE_GMS"}
    if gms is not None:
        env["NOTARY_LIVE_GMS"] = gms
    r = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-rs", "-p", "no:cacheprovider",
         "tests/test_integration_roundtrip.py", *args],
        capture_output=True, text=True, timeout=120, cwd=str(ROOT), env=env,
    )
    return r.stdout + r.stderr


def test_live_tests_are_skipped_unless_asked_for():
    out = _run_live_file(None)
    assert "1 skipped" in out, out
    assert "NOTARY_LIVE_GMS" in out, out


def test_another_program_is_skipped_and_never_written_to(stand_in):
    gms, seen = stand_in(None)
    out = _run_live_file(gms)
    assert "1 skipped" in out, out[-800:]
    assert seen and {method for method, _ in seen} == {"GET"}, seen


def _datahub_config(server_type):
    """The identifying part of what DataHub's /config servlet returns."""
    return {
        "noCode": "true",
        "versions": {"acryldata/datahub": {"version": "v1.5.0.6", "commit": "0"}},
        "datahub": {"serverType": server_type},
    }


def test_a_datahub_quickstart_is_accepted(stand_in):
    gms, seen = stand_in(_datahub_config("quickstart"))
    out = _run_live_file(gms, "--collect-only")
    assert "10 tests collected" in out, out[-800:]
    assert seen == [("GET", "/config")], seen


def test_a_datahub_that_is_not_a_quickstart_is_skipped(stand_in):
    gms, seen = stand_in(_datahub_config("prod"))
    out = _run_live_file(gms)
    assert "1 skipped" in out, out[-800:]
    assert seen and {method for method, _ in seen} == {"GET"}, seen
