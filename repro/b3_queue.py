"""Batch 3 (stakeholder, designs/b3_stakeholder.md): 6 arms x 3 blocks of 10 tags (_b3s00.._b3s29), msi only.
  python b3_queue.py -> runs/b3_queue.json ; python remote_pool.py --queue=runs/b3_queue.json --hosts=msi
  python b3_queue.py --smoke GENS -> runs/b3_smoke.txt (host out script args) for the pre-freeze scorer gate"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ARMS = {"P": ["--world", "A", "--set", "PERSIST=1"],
        "PC": ["--world", "A", "--set", "PERSIST=1", "NODEATH=1", "INV_FREE=1"],
        "PN": ["--world", "A", "--set", "PERSIST=1", "NODEATH=1"],
        "PI": ["--world", "A", "--set", "PERSIST=1", "INV_FREE=1"],
        "RC": ["--world", "A", "--set", "PERSIST=0", "NODEATH=1", "INV_FREE=1"],
        "PCshuf": ["--world", "A", "--ctrl", "shuf", "--set", "PERSIST=1", "NODEATH=1", "INV_FREE=1"]}


def jobs(gens):
    q = []
    for b in range(3):
        tags = ",".join(f"_b3s{b * 10 + i:02d}" for i in range(10))
        for arm, a in ARMS.items():
            i = a.index("--set")
            q.append(dict(out=f"e3c_{arm}_b3s{b}", script="e3c_sim.py", kind="cpu", ram=0.6, hosts=["msi"],
                          args=a[:i] + ["--tags", tags, "--gens", str(gens)] + a[i:]))
    return q


def main():
    if len(sys.argv) > 2 and sys.argv[1] == "--smoke":
        with open(os.path.join(HERE, "runs", "b3_smoke.txt"), "w") as f:
            for j in jobs(int(sys.argv[2])):
                f.write(" ".join(["msi", "smoke3/" + j["out"], j["script"]] + j["args"]) + "\n")
        print("smoke list written"); return
    q = jobs(300)
    json.dump(q, open(os.path.join(HERE, "runs", "b3_queue.json"), "w"), indent=1)
    print(len(q), "jobs")


if __name__ == "__main__":
    main()
