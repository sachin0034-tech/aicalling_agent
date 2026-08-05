import site
import os
import re

target = os.path.join("streamlit", "web", "server", "starlette", "starlette_gzip_middleware.py")

patched = False
for base in site.getsitepackages():
    path = os.path.join(base, target)
    if not os.path.exists(path):
        continue
    content = open(path).read()
    fixed = re.sub(
        r'(responder\s*=\s*_MediaAwareGZipResponder\([^)]+compresslevel=self\.compresslevel)\s*\)',
        r'\1, thread_minimum_size=0)',
        content,
    )
    if fixed != content:
        open(path, "w").write(fixed)
        print(f"Patched: {path}")
        patched = True
    else:
        print(f"Already patched or pattern not found: {path}")
    break

if not patched:
    print("starlette_gzip_middleware.py not found in site-packages")
