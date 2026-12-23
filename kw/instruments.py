"""kw.instruments: fetch the recorded instruments from their authors' own repositories (3,222 files, about 480 MB).
    python -m kw.instruments              everything
    python -m kw.instruments keys/rhodes drums/virt     only these folders
    python -m kw.instruments --list       what there is, whose it is, what is already here
Every file is pinned to one commit and checked, so everybody gets the same sound. Run it again to finish a broken download."""
import collections, hashlib, json, os, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from .core import HOME
DIR = os.path.join(HOME, "instruments")


def files():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "instruments.json"), encoding="utf-8") as f: R = json.load(f)
    return [(rel, f"https://raw.githubusercontent.com/{repo}/{r['commit']}/{urllib.parse.quote(path)}", sha, size, repo) for repo, r in R.items() for rel, path, sha, size in r["files"]]


def _ok(rel, sha, size):
    p = os.path.join(DIR, rel)
    if not os.path.exists(p) or os.path.getsize(p) != size: return False
    with open(p, "rb") as f: return hashlib.sha1(b"blob %d\0" % size + f.read()).hexdigest() == sha


def _get(q):
    rel, url, sha, size, _ = q; p = os.path.join(DIR, rel); err = None
    for k in range(5):
        try:
            with urllib.request.urlopen(url, timeout=60) as r: b = r.read()
            if hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() != sha: raise OSError("checksum differs")
            os.makedirs(os.path.dirname(p), exist_ok=True); t = p + ".part"
            with open(t, "wb") as f: f.write(b)
            os.replace(t, p); return None
        except Exception as e: err = e; time.sleep(1.5 * 2 ** k)
    return f"{rel}: {err}"


def main(a):
    F = files(); pick = [x.strip("/\\").replace("\\", "/") for x in a if not x.startswith("-")]
    if pick: F = [q for q in F if any(q[0].startswith(x + "/") for x in pick)]
    if not F: sys.exit(f"nothing is called {pick}; try --list")
    if "--list" in a:
        g = collections.defaultdict(lambda: [0, 0, 0, set()])
        for rel, _, _, size, repo in F: c = g["/".join(rel.split("/")[:2])]; c[0] += 1; c[1] += size; c[2] += os.path.exists(os.path.join(DIR, rel)); c[3].add(repo)
        for k, (n, b, h, r) in sorted(g.items()): print(f"{k:16s} {h:5d} of {n:5d} files here  {b / 1e6:6.0f} MB   github.com/{', '.join(sorted(r))}")
        return
    with ThreadPoolExecutor(8) as ex: have = list(ex.map(lambda q: _ok(q[0], q[2], q[3]), F))
    want = [q for q, h in zip(F, have) if not h]; print(f"{len(F) - len(want)} here, {len(want)} to fetch ({sum(q[3] for q in want) / 1e6:.0f} MB) into {DIR}", flush=True); bad = []
    with ThreadPoolExecutor(16) as ex:
        for i, e in enumerate(ex.map(_get, want), 1):
            if e: bad.append(e)
            if i % 250 == 0: print(f"  {i} of {len(want)}", flush=True)
    if bad: sys.exit(f"{len(bad)} failed; run it again. First: {bad[0]}")
    print("done")


if __name__ == "__main__": main(sys.argv[1:])
