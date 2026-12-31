"""Hash and compress an archival study working tree."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib

r = Path.cwd()
files = sorted(
    f
    for f in r.rglob("*")
    if f.is_file() and "__pycache__" not in f.parts and f.name != "SHA256_RELEASE.txt"
)
manifest = r / "SHA256_RELEASE.txt"
manifest.write_text(
    "\n".join(
        hashlib.sha256(f.read_bytes()).hexdigest() + "  " + str(f.relative_to(r))
        for f in files
    )
    + "\n"
)
p = r.parent / (r.name + ".zip")
with ZipFile(p, "w", ZIP_DEFLATED, compresslevel=3) as z:
    for f in files + [manifest]:
        z.write(f, f.relative_to(r.parent))
with ZipFile(p) as z:
    assert z.testzip() is None
    print(len(z.namelist()), p.stat().st_size)
