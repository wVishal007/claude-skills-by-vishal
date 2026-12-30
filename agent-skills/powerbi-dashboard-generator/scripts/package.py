"""ZIP a folder and verify the archive."""
import os, sys, zipfile
from validate import check_zip

def make_zip(folder, out):
    parent = os.path.dirname(os.path.abspath(folder))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for d, dirs, files in os.walk(folder):
            dirs[:] = [x for x in dirs if x != "__pycache__"]
            for f in sorted(files):
                z.write(os.path.join(d, f), os.path.relpath(os.path.join(d, f), parent))
    if not check_zip(out):
        raise RuntimeError("ZIP integrity check failed")
    return out

if __name__ == "__main__":
    print(make_zip(sys.argv[1], sys.argv[2]))
