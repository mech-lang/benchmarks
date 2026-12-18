from pathlib import Path
import hashlib,sys
root=Path(sys.argv[1])
def sha(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
pin=root/"SHA256SUMS"
records=[]
for p in sorted(root.rglob("*")):
    if p.is_symlink():raise ValueError(p)
    if p.is_file() and p!=pin:
        if '__pycache__' in p.parts: raise ValueError(p)
        records.append(f"{sha(p)}  {p.relative_to(root)}\n")
pin.write_text(''.join(records))
print(sha(pin))

