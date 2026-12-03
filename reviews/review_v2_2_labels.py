"""List bracketed labels in the v2 parts of paper.md and check each exists in repro/numbers.txt (exact, parent prefix or wildcard)."""
import re, sys, fnmatch
R = sys.argv[1]
keys = [l.split(" ", 1)[0] for l in open(R + "/repro/numbers.txt", encoding="utf8") if l.strip()]
P = open(R + "/paper.md", encoding="utf8").read().splitlines()
rng = list(range(16, 22)) + list(range(79, 95)) + list(range(400, 556)) + [304, 339, 340, 560, 564, 565]
seen = []
for i in rng:
    for br in re.findall(r"\[([A-Z]{1,2}\.[^\]]+)\]", P[i]):
        for lab in [x.strip() for x in br.split(",")]:
            if lab and lab not in seen: seen.append(lab)
for lab in seen:
    if "*" in lab: m = [k for k in keys if fnmatch.fnmatch(k, lab)]
    else: m = [k for k in keys if k == lab or k.startswith(lab + ".")]
    print(f"{lab:40s} {len(m):4d} {m[0] if m else 'MISSING'}")
print(len(seen), "labels")
