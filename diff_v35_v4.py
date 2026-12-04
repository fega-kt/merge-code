#!/usr/bin/env python3
"""So sánh nội dung v35 (ngo-backend, ngo-frontend) với v4 (7 repo tách) - chỉ đọc.

  python diff_v35_v4.py                       # dùng đường dẫn mặc định bên dưới
  python diff_v35_v4.py --only rfa            # chỉ module có 'rfa' trong key
  python diff_v35_v4.py --v35 D:\\temp7 --v4 D:\\temp7\\v4 --out report\\v35-vs-v4

Vì v35 là monorepo còn v4 tách repo, đường dẫn không khớp nhau. Mỗi file được quy về một "key":
  <be|fe>/<tên lib bỏ tiền tố số>/<phần còn lại>
  vd  ngo-backend/libs/rfa/src/entities/car/car.entity.ts          -> be/rfa/src/entities/car/car.entity.ts
      v4/backend-core-entity/libs/02.rfa/src/entities/car/...      -> be/rfa/src/entities/car/...
File không khớp key sẽ được ghép lại theo 3 đoạn cuối của đường dẫn, rồi theo tên file (chỉ khi duy nhất ở cả 2 bên).
Trạng thái: same | ws-only (chỉ khác khoảng trắng/xuống dòng) | diff | only-v35 | only-v4 | moved-*
"""
import argparse
import csv
import difflib
import os
import re
import sys
from collections import defaultdict

V35_REPOS = ["ngo-backend", "ngo-frontend"]
V4_REPOS = ["backend-rfa", "backend-core", "backend-core-entity", "backend-core-lib",
            "frontend-rfa", "frontend-admin", "frontend-core"]

SKIP_DIRS = {"node_modules", ".git", "dist", ".nx", ".yarn", ".husky", ".vscode", ".claude", ".codegraph",
             ".plans", ".plan", ".docker", ".headroom", ".azure-pipelines", ".azure-pipilines", "coverage",
             ".next", "build", "out-tsc", ".idea"}
EXTS = {".ts", ".tsx", ".js", ".jsx", ".json", ".scss", ".css", ".less", ".html", ".sql", ".md", ".yml", ".yaml",
        ".sh", ".mjs", ".cjs"}
SKIP_FILES = {"yarn.lock", "package-lock.json"}
CONTAINERS = {"libs", "apps", "jobs", "clients", "01.libs", "02.apps"}
NUM = re.compile(r"^\d+\.")


def side_of(repo):
    return "fe" if "frontend" in repo else "be"


def norm_key(repo, rel_parts):
    parts = list(rel_parts)
    if parts and parts[0].lower() in CONTAINERS:
        parts = parts[1:]
    if parts:
        parts[0] = NUM.sub("", parts[0])
    return (side_of(repo) + "/" + "/".join(parts)).lower()


def walk_repo(root, repo):
    base = os.path.join(root, repo)
    out = []
    if not os.path.isdir(base):
        print(f"! thiếu repo: {base}", file=sys.stderr)
        return out
    for dp, dns, fns in os.walk(base):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            if fn in SKIP_FILES or os.path.splitext(fn)[1].lower() not in EXTS:
                continue
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, base).split(os.sep)
            out.append((norm_key(repo, rel), repo + "/" + "/".join(rel), full))
    return out


def read_lines(path):
    with open(path, "rb") as f:
        data = f.read()
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("latin-1")
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def squash(lines):
    return [" ".join(l.split()) for l in lines]


def compare(p35, p4):
    a, b = read_lines(p35), read_lines(p4)
    if a == b:
        return "same", 0, 0, None
    if [l for l in squash(a) if l] == [l for l in squash(b) if l]:
        return "ws-only", 0, 0, None
    d = list(difflib.unified_diff(a, b, "v35", "v4", lineterm="", n=2))
    plus = sum(1 for l in d if l.startswith("+") and not l.startswith("+++"))
    minus = sum(1 for l in d if l.startswith("-") and not l.startswith("---"))
    return "diff", minus, plus, d  # minus = dòng chỉ có ở v35, plus = dòng chỉ có ở v4


def tail(key, n):
    return "/".join(key.split("/")[-n:])


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--v35", default=r"D:\temp7")
    ap.add_argument("--v4", default=r"D:\temp7\v4")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "report", "v35-vs-v4"))
    ap.add_argument("--only", help="chỉ giữ key chứa chuỗi này (vd: rfa, entities)")
    args = ap.parse_args()

    v35 = [e for r in V35_REPOS for e in walk_repo(args.v35, r)]
    v4 = [e for r in V4_REPOS for e in walk_repo(args.v4, r)]
    if args.only:
        v35 = [e for e in v35 if args.only.lower() in e[0]]
        v4 = [e for e in v4 if args.only.lower() in e[0]]
    print(f"v35: {len(v35)} file | v4: {len(v4)} file", file=sys.stderr)

    by35 = {e[0]: e for e in v35}
    by4 = defaultdict(list)
    for e in v4:
        by4[e[0]].append(e)

    pairs = []  # (status_kind, key35, [v4 entries])
    left35 = []
    for k, e in by35.items():
        if k in by4:
            pairs.append(("path", e, by4.pop(k)))
        else:
            left35.append(e)
    left4 = [e for lst in by4.values() for e in lst]

    # ghép lại file bị chuyển chỗ: 3 đoạn cuối, rồi tên file; chỉ khi duy nhất ở cả hai bên
    for n, label in ((3, "moved-path"), (1, "moved-name")):
        c35, c4 = defaultdict(list), defaultdict(list)
        for e in left35:
            c35[tail(e[0], n)].append(e)
        for e in left4:
            c4[tail(e[0], n)].append(e)
        used35, used4 = set(), set()
        for t, l35 in c35.items():
            if len(l35) == 1 and len(c4.get(t, [])) == 1:
                pairs.append((label, l35[0], c4[t]))
                used35.add(l35[0][1])
                used4.add(c4[t][0][1])
        left35 = [e for e in left35 if e[1] not in used35]
        left4 = [e for e in left4 if e[1] not in used4]

    os.makedirs(os.path.join(args.out, "diffs"), exist_ok=True)
    rows = []
    for kind, e35, e4s in pairs:
        best = None
        for e4 in e4s:
            st, minus, plus, d = compare(e35[2], e4[2])
            cand = (st, minus, plus, d, e4)
            order = {"same": 0, "ws-only": 1, "diff": 2}
            if best is None or (order[st], minus + plus) < (order[best[0]], best[1] + best[2]):
                best = cand
        st, minus, plus, d, e4 = best
        status = st if kind == "path" else f"{kind}:{st}"
        diff_file = ""
        if d:
            diff_file = re.sub(r"[^\w.\-]+", "_", e35[0])[-140:] + ".diff"
            with open(os.path.join(args.out, "diffs", diff_file), "w", encoding="utf-8") as f:
                f.write(f"--- v35 {e35[1]}\n+++ v4  {e4[1]}\n" + "\n".join(d[2:]) + "\n")
        rows.append([status, e35[0], e35[1], e4[1], len(e4s) if len(e4s) > 1 else "", minus, plus, diff_file])
    for e in left35:
        rows.append(["only-v35", e[0], e[1], "", "", "", "", ""])
    for e in left4:
        rows.append(["only-v4", e[0], "", e[1], "", "", "", ""])
    rows.sort(key=lambda r: (r[0], r[1]))

    header = ["status", "key", "v35_file", "v4_file", "v4_copies", "lines_only_v35", "lines_only_v4", "diff"]
    with open(os.path.join(args.out, "files.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

    # ---- summary.md
    def module(key):
        p = key.split("/")
        return "/".join(p[:2])

    stat = defaultdict(lambda: defaultdict(int))
    for r in rows:
        stat[module(r[1])][r[0].split(":")[0] if not r[0].startswith("moved") else "moved"] += 1
    cols = ["same", "ws-only", "diff", "moved", "only-v35", "only-v4"]
    tot = defaultdict(int)
    md = ["# So sánh v35 (deploy/doji) với v4 (v2.0.16)\n",
          f"- v35: {len(v35)} file, v4: {len(v4)} file",
          "- `diff`: cùng file, nội dung khác | `ws-only`: chỉ khác khoảng trắng/xuống dòng | "
          "`moved`: ghép theo tên vì khác đường dẫn | `only-v35`: v4 không có | `only-v4`: v35 không có\n",
          "## Theo module\n", "| module | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for m in sorted(stat):
        md.append(f"| {m} | " + " | ".join(str(stat[m][c]) for c in cols) + " |")
        for c in cols:
            tot[c] += stat[m][c]
    md.append("| **tổng** | " + " | ".join(f"**{tot[c]}**" for c in cols) + " |")

    diffs = [r for r in rows if r[0].endswith("diff") and r[5] != ""]
    diffs.sort(key=lambda r: -(r[5] + r[6]))
    md += ["\n## 40 file lệch nhiều nhất\n", "| dòng chỉ v35 | dòng chỉ v4 | file v35 | file v4 | diff |", "|---|---|---|---|---|"]
    for r in diffs[:40]:
        md.append(f"| {r[5]} | {r[6]} | {r[2]} | {r[3]} | diffs/{r[7]} |")

    ent = [r for r in rows if ".entity." in r[1] and r[0] != "same"]
    md += [f"\n## Entity lệch ({len(ent)} file)\n", "| status | key | dòng chỉ v35 | dòng chỉ v4 |", "|---|---|---|---|"]
    for r in ent:
        md.append(f"| {r[0]} | {r[1]} | {r[5]} | {r[6]} |")

    dups = [r for r in rows if r[4] != ""]
    if dups:
        md += [f"\n## File có nhiều bản trong v4 ({len(dups)}) - so với bản gần v35 nhất\n",
               "Nghĩa là cùng một file đang nằm ở nhiều repo v4; nên kiểm tra các bản này có giống nhau không.\n"]
        for r in dups[:60]:
            md.append(f"- {r[1]} ({r[4]} bản)")
    with open(os.path.join(args.out, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    print("\n".join(md[:14 + len(stat)]))
    print(f"\nĐã ghi: {args.out}\\summary.md | files.csv | diffs\\ ({sum(1 for r in rows if r[7])} file diff)")


if __name__ == "__main__":
    main()
