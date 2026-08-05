import os
import sys
import inspect

# Diagnose the exact class structure before patching anything
import starlette.middleware.gzip as _sgzip

print("=== STARLETTE GZIP DIAGNOSIS ===")
try:
    print(f"GZipResponder.__init__ sig: {inspect.signature(_sgzip.GZipResponder.__init__)}")
except Exception as e:
    print(f"GZipResponder.__init__ sig error: {e}")

try:
    import streamlit.web.server.starlette.starlette_gzip_middleware as _st_gzip
    for _name in dir(_st_gzip):
        _obj = getattr(_st_gzip, _name)
        if isinstance(_obj, type) and "Gzip" in _name or isinstance(_obj, type) and "GZip" in _name:
            print(f"Class: {_name}")
            print(f"  bases: {_obj.__bases__}")
            print(f"  mro:   {_obj.__mro__}")
            if hasattr(_obj, "__init__"):
                try:
                    print(f"  __init__ sig: {inspect.signature(_obj.__init__)}")
                except Exception as e:
                    print(f"  __init__ sig error: {e}")
except Exception as e:
    print(f"Streamlit gzip import error: {e}")
print("=================================")

# Patch: make GZipResponder.__init__ accept thread_minimum_size as optional
# and forward only the args the original actually accepts
_orig_gzip_init = _sgzip.GZipResponder.__init__
_orig_sig = None
try:
    _orig_sig = inspect.signature(_orig_gzip_init)
except Exception:
    pass

def _patched_gzip_init(self, app, minimum_size, *, compresslevel=9, thread_minimum_size=500 * 1024):
    if _orig_sig and "thread_minimum_size" in _orig_sig.parameters:
        _orig_gzip_init(self, app, minimum_size, compresslevel=compresslevel, thread_minimum_size=thread_minimum_size)
    else:
        _orig_gzip_init(self, app, minimum_size, compresslevel=compresslevel)

_sgzip.GZipResponder.__init__ = _patched_gzip_init

# Start Streamlit in this same process
port = os.environ.get("PORT", "8501")
sys.argv = [
    "streamlit", "run", "app.py",
    "--server.port", port,
    "--server.address", "0.0.0.0",
    "--server.headless", "true",
]

from streamlit.web import cli as stcli
sys.exit(stcli.main())
