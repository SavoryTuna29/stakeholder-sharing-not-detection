"""Check prereg/*.sha256 (v2) against shipped files, raw and LF-normalised. Usage: python hashcheck.py repo"""
import hashlib, os, sys, glob
R = sys.argv[1]
def find(p):
    b = os.path.basename(p)
    for c in (os.path.join(R, "prereg", b), os.path.join(R, "repro", p), os.path.join(R, "repro", "sim", b), os.path.join(R, "repro", b)):
        if os.path.isfile(c): return c
for h in sorted(glob.glob(os.path.join(R, "prereg", "b1[2-8]*.sha256"))):
    for line in open(h):
        if not line.strip() or line.startswith("#"): continue
        want, p = line.split()[0], line.split()[1].lstrip("*")
        f = find(p)
        if not f: print(os.path.basename(h), p, "MISSING"); continue
        raw = open(f, "rb").read(); lf = raw.replace(b"\r\n", b"\n")
        r, l = hashlib.sha256(raw).hexdigest() == want, hashlib.sha256(lf).hexdigest() == want
        print(os.path.basename(h), p, "->", os.path.relpath(f, R), "raw" if r else "", "LF" if l else "", "" if (r or l) else "MISMATCH", "crlf" if b"\r\n" in raw else "")
# second pass: LF->CRLF
print("--- CRLF pass")
n = {"raw": 0, "LF": 0, "CRLF": 0, "none": 0}
for h in sorted(glob.glob(os.path.join(R, "prereg", "b1[2-8]*.sha256"))):
    for line in open(h):
        if not line.strip() or line.startswith("#"): continue
        want, p = line.split()[0], line.split()[1].lstrip("*")
        raw = open(find(p), "rb").read(); lf = raw.replace(b"\r\n", b"\n"); cr = lf.replace(b"\n", b"\r\n")
        k = "raw" if hashlib.sha256(raw).hexdigest() == want else "LF" if hashlib.sha256(lf).hexdigest() == want else "CRLF" if hashlib.sha256(cr).hexdigest() == want else "none"
        n[k] += 1
print(n)
