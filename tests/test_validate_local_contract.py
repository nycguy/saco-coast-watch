import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "scripts" / "validate-local.sh"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


def free_port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def shell(command, *, env=None):
    return subprocess.run(
        ["bash", "-c", command],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )


class ValidateLocalContractTests(unittest.TestCase):
    def test_default_and_alternate_loopback_ports_serve_the_assembled_artifact(self):
        for port in (18765, free_port()):
            with self.subTest(port=port), tempfile.TemporaryDirectory() as directory:
                Path(directory, "index.html").write_text("<title>SacoCast | fixture</title>\n", encoding="utf-8")
                result = shell(
                    "source scripts/validate-local.sh; "
                    f"start_local_server {port} {directory}; "
                    f"wait_for_local_artifact {port}; "
                    "cleanup_local_server",
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertNotIn("Address already in use", result.stderr)

    def test_occupied_port_is_rejected_without_killing_existing_server(self):
        port = free_port()
        server = ThreadingHTTPServer(("127.0.0.1", port), QuietHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = shell(
                "source scripts/validate-local.sh; "
                f"require_local_port_available {port}",
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("occupied", result.stderr)
            with socket.create_connection(("127.0.0.1", port), timeout=1):
                pass
        finally:
            server.shutdown()
            server.server_close()

    def test_wrong_server_response_is_rejected_and_server_is_cleaned_up(self):
        port = free_port()
        with tempfile.TemporaryDirectory() as directory:
            Path(directory, "index.html").write_text("<title>Other application</title>\n", encoding="utf-8")
            result = shell(
                "source scripts/validate-local.sh; set +e; "
                f"start_local_server {port} {directory}; "
                f"wait_for_local_artifact {port} '<title>SacoCast |' 5; status=$?; cleanup_local_server; exit $status",
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("wrong server response", result.stderr)
            with self.assertRaises(OSError):
                socket.create_connection(("127.0.0.1", port), timeout=0.2)

    def test_unavailable_artifact_is_rejected_and_server_is_cleaned_up(self):
        port = free_port()
        with tempfile.TemporaryDirectory() as directory:
            result = shell(
                "source scripts/validate-local.sh; set +e; "
                f"start_local_server {port} {directory}; "
                f"wait_for_local_artifact {port} '<title>SacoCast |' 1; status=$?; cleanup_local_server; exit $status",
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("artifact unavailable", result.stderr)
            with self.assertRaises(OSError):
                socket.create_connection(("127.0.0.1", port), timeout=0.2)

    def test_runner_uses_one_loopback_origin_for_all_listed_consumers(self):
        source = RUNNER.read_text(encoding="utf-8")
        self.assertIn('export SACOCAST_SMOKE_URL="$base_url"', source)
        self.assertIn('export SACOCAST_MAP_BASE_URL="$base_url"', source)
        self.assertIn('export SACOCAST_EASTCAST_BASE_URL="${base_url}eastcast/"', source)
        self.assertIn('--bind 127.0.0.1', source)
        self.assertIn("tide_outlook_smoke.py", source)


if __name__ == "__main__":
    unittest.main()
