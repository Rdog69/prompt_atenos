"""Vercel entry point: serves the same stdlib app as rehearsal/web.py. Vercel's Python runtime needs a top-level
class named `handler` that subclasses BaseHTTPRequestHandler. Logs go to /tmp because the filesystem is read-only."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "rehearsal"))
os.environ.setdefault("REHEARSE_LOG_DIR", "/tmp/rehearse")
os.environ.setdefault("VIREON_DATA", os.path.join(ROOT, "vireon_data", "vireon-data"))

from web import Handler  # noqa: E402


class handler(Handler):
    pass
