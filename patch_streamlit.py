import site
import os
import re

target = os.path.join("streamlit", "web", "server", "starlette", "starlette_gzip_middleware.py")

for base in site.getsitepackages():
    path = os.path.join(base, target)
    if not os.path.exists(path):
        continue

    print(f"Found: {path}")
    content = open(path).read()

    if "thread_minimum_size" in content:
        print("Already patched — nothing to do.")
        break

    # Print lines around the problem area for debugging
    for i, line in enumerate(content.splitlines()):
        if "compresslevel" in line or "_MediaAwareGZipResponder" in line:
            print(f"  line {i+1}: {repr(line)}")

    # Patch: insert thread_minimum_size=0 on the same line as compresslevel
    fixed = re.sub(
        r"(compresslevel=self\.compresslevel)(\s*\n\s*\))",
        r"\1, thread_minimum_size=0\2",
        content,
    )

    if fixed == content:
        # Fallback: maybe it's all on one line
        fixed = content.replace(
            "compresslevel=self.compresslevel)",
            "compresslevel=self.compresslevel, thread_minimum_size=0)",
        )

    if fixed != content:
        open(path, "w").write(fixed)
        print("Patched successfully.")
    else:
        print("ERROR: could not apply patch — pattern not matched.")
    break
else:
    print("ERROR: starlette_gzip_middleware.py not found in any site-packages path.")
    print("Searched:", site.getsitepackages())
