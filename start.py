import os
import sys

# Starlette 1.x made thread_minimum_size a required kwarg on GZipResponder.__init__,
# but Streamlit 1.61's internal middleware doesn't pass it. Patch the class in-memory
# before Streamlit sets up its ASGI stack so every GZipResponder instantiation works.
import starlette.middleware.gzip as _sgzip

_orig_gzip_init = _sgzip.GZipResponder.__init__

def _patched_gzip_init(self, app, minimum_size, *, compresslevel=9, thread_minimum_size=500 * 1024):
    _orig_gzip_init(self, app, minimum_size, compresslevel=compresslevel, thread_minimum_size=thread_minimum_size)

_sgzip.GZipResponder.__init__ = _patched_gzip_init

# Start Streamlit in this same process (patch stays in effect)
port = os.environ.get("PORT", "8501")
sys.argv = [
    "streamlit", "run", "app.py",
    "--server.port", port,
    "--server.address", "0.0.0.0",
    "--server.headless", "true",
]

from streamlit.web import cli as stcli
sys.exit(stcli.main())
