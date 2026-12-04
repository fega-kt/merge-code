#!/usr/bin/env python3
"""So sánh nội dung giữa bản khách hàng (customer) và bản chuẩn mới (release). Chỉ đọc.

  python diff_versions.py check --config cfg.json            # in bảng branch/commit từng repo
  python diff_versions.py diff  --config cfg.json [--only rfa]  # sinh summary.md, files.csv, diffs/
  python diff_versions.py slice --config cfg.json            # cắt files.csv thành CSV theo repo release

Hai bên có thể khác repo, khác project, khác cấu trúc thư mục (vd monorepo vs nhiều repo tách),
nên mỗi file được quy về một "key":
  <be|fe>/<tên lib bỏ tiền tố số>/<phần còn lại>
Ghép theo 3 tầng: (1) key trùng, (2) 3 đoạn cuối đường dẫn, (3) tên file; tầng 2-3 chỉ ghép khi duy nhất ở cả hai bên.
Trạng thái: same | ws-only | diff | only-customer | only-release | moved-path:* | moved-name:*
Đã biết: ghép tầng 2-3 có thể sai, kết quả `files.csv` chỉ để định hướng, phải tự xác nhận khi phân tích.
"""
import argparse
import csv
import difflib
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

DEFAULT_SKIP_DIRS = {"node_modules", ".git", "dist", ".nx", ".yarn", ".husky", ".vscode", ".claude",
                     ".codegraph", ".plans", ".plan", ".docker", ".headroom", ".azure-pipelines",
                     ".azure-pipilines", "coverage", ".next", "build", "out-tsc", ".idea"}
DEFAULT_EXTS = {".ts", ".tsx", ".js", ".jsx", ".json", ".scss", ".css", ".less", ".html", ".sql", ".md",
                ".yml", ".yaml", ".sh", ".mjs", ".cjs"}
DEFAULT_SKIP_FILES = {"yarn.lock", "package-lock.json"}
DEFAULT_CONTAINERS = ["libs", "apps", "jobs", "clients", "01.libs", "02.apps"]
NUM = re.compile(r"^\d+\.")


def load_cfg(path):
    with open(path, encoding="utf-8-sig") as f:  # utf-8-sig: chấp nhận file config có BOM (hay gặp trên Windows)
        cfg = json.load(f)
    for k in ("customer", "release"):
        if k not in cfg or "root" not in cfg[k] or "repos" not in cfg[k]:
            sys.exit(f"config thiếu '{k}' (cần root và repos)")
    cfg.setdefault("container_dirs", DEFAULT_CONTAINERS)
    cfg.setdefault("frontend_marker", "frontend")
    cfg.setdefault("skip_dirs", sorted(DEFAULT_SKIP_DIRS))
    cfg.setdefault("extensions", sorted(DEFAULT_EXTS))
    cfg.setdefault("skip_files", sorted(DEFAULT_SKIP_FILES))
    cfg.setdefault("scope_modules", [])
    cfg.setdefault("out", os.path.join("report", "compare"))
    return cfg


def git(repo, *args):
    try:
        p = subprocess.run(["git", "-C", repo, *args], capture_output=True, timeout=120)
        return p.stdout.decode("utf-8", "replace").strip() if p.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def side_of(cfg, repo):
    return "fe" if cfg["frontend_marker"] in repo.lower() else "be"


def norm_key(cfg, repo, rel_parts):
    parts = list(rel_parts)
    containers = {c.lower() for c in cfg["container_dirs"]}
    if parts and parts[0].lower() in containers:
        parts = parts[1:]
    if parts:
        parts[0] = NUM.sub("", parts[0])
    return (side_of(cfg, repo) + "/" + "/".join(parts)).lower()


def walk_repo(cfg, root, repo):
    base = os.path.join(root, repo)
    out = []
    if not os.path.isdir(base):
        print(f"! thiếu repo: {base}", file=sys.stderr)
        return out
    skip_dirs, exts, skip_files = set(cfg["skip_dirs"]), set(cfg["extensions"]), set(cfg["skip_files"])
    for dp, dns, fns in os.walk(base):
        dns[:] = [d for d in dns if d not in skip_dirs]
        for fn in fns:
            if fn in skip_files or os.path.splitext(fn)[1].lower() not in exts:
                continue
            full = os.path.join(dp, fn)
            rel = os.path.relpath(full, base).split(os.sep)
            out.append((norm_key(cfg, repo, rel), repo + "/" + "/".join(rel), full))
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


def compare(pa, pb):
    a, b = read_lines(pa), read_lines(pb)
    if a == b:
        return "same", 0, 0, None
    if [l for l in squash(a) if l] == [l for l in squash(b) if l]:
        return "ws-only", 0, 0, None
    d = list(difflib.unified_diff(a, b, "customer", "release", lineterm="", n=2))
    plus = sum(1 for l in d if l.startswith("+") and not l.startswith("+++"))
    minus = sum(1 for l in d if l.startswith("-") and not l.startswith("---"))
    return "diff", minus, plus, d  # minus: dòng chỉ có ở customer, plus: dòng chỉ có ở release


def tail(key, n):
    return "/".join(key.split("/")[-n:])


# ------------------------------------------------------------------ check
def cmd_check(cfg):
    fork = cfg.get("fork_date", "")
    print(f"{'phía':9} {'repo':26} {'branch':18} {'commit mới nhất':22} commit từ mốc tách")
    for side in ("customer", "release"):
        for repo in cfg[side]["repos"]:
            p = os.path.join(cfg[side]["root"], repo)
            if not os.path.isdir(p):
                print(f"{side:9} {repo:26} (không có thư mục {p})")
                continue
            br = git(p, "branch", "--show-current") or "(detached)"
            last = git(p, "log", "-1", "--format=%h %ad", "--date=short")
            cnt = git(p, "rev-list", "--count", f"--since={fork}", "HEAD") if fork else ""
            print(f"{side:9} {repo:26} {br:18} {last:22} {cnt}")
    print("\nLưu ý: hai bên không có lịch sử git chung nên so theo nội dung file, không phải git diff giữa 2 branch.")


# ------------------------------------------------------------------ diff
def cmd_diff(cfg, only, out_dir):
    a = [e for r in cfg["customer"]["repos"] for e in walk_repo(cfg, cfg["customer"]["root"], r)]
    b = [e for r in cfg["release"]["repos"] for e in walk_repo(cfg, cfg["release"]["root"], r)]
    if only:
        a = [e for e in a if only.lower() in e[0]]
        b = [e for e in b if only.lower() in e[0]]
    print(f"customer: {len(a)} file | release: {len(b)} file", file=sys.stderr)

    bya = {e[0]: e for e in a}
    byb = defaultdict(list)
    for e in b:
        byb[e[0]].append(e)
    pairs, left_a = [], []
    for k, e in bya.items():
        if k in byb:
            pairs.append(("path", e, byb.pop(k)))
        else:
            left_a.append(e)
    left_b = [e for lst in byb.values() for e in lst]

    for n, label in ((3, "moved-path"), (1, "moved-name")):
        ca, cb = defaultdict(list), defaultdict(list)
        for e in left_a:
            ca[tail(e[0], n)].append(e)
        for e in left_b:
            cb[tail(e[0], n)].append(e)
        ua, ub = set(), set()
        for t, la in ca.items():
            if len(la) == 1 and len(cb.get(t, [])) == 1:
                pairs.append((label, la[0], cb[t]))
                ua.add(la[0][1])
                ub.add(cb[t][0][1])
        left_a = [e for e in left_a if e[1] not in ua]
        left_b = [e for e in left_b if e[1] not in ub]

    os.makedirs(os.path.join(out_dir, "diffs"), exist_ok=True)
    rows = []
    order = {"same": 0, "ws-only": 1, "diff": 2}
    for kind, ea, ebs in pairs:
        best = None
        for eb in ebs:
            st, minus, plus, d = compare(ea[2], eb[2])
            if best is None or (order[st], minus + plus) < (order[best[0]], best[1] + best[2]):
                best = (st, minus, plus, d, eb)
        st, minus, plus, d, eb = best
        status = st if kind == "path" else f"{kind}:{st}"
        diff_file = ""
        if d:
            diff_file = re.sub(r"[^\w.\-]+", "_", ea[0])[-140:] + ".diff"
            with open(os.path.join(out_dir, "diffs", diff_file), "w", encoding="utf-8") as f:
                f.write(f"--- customer {ea[1]}\n+++ release  {eb[1]}\n" + "\n".join(d[2:]) + "\n")
        rows.append([status, ea[0], ea[1], eb[1], len(ebs) if len(ebs) > 1 else "", minus, plus, diff_file])
    rows += [["only-customer", e[0], e[1], "", "", "", "", ""] for e in left_a]
    rows += [["only-release", e[0], "", e[1], "", "", "", ""] for e in left_b]
    rows.sort(key=lambda r: (r[0], r[1]))

    header = ["status", "key", "customer_file", "release_file", "release_copies",
              "lines_only_customer", "lines_only_release", "diff"]
    with open(os.path.join(out_dir, "files.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

    def module(key):
        return "/".join(key.split("/")[:2])

    cols = ["same", "ws-only", "diff", "moved", "only-customer", "only-release"]
    stat = defaultdict(lambda: defaultdict(int))
    for r in rows:
        stat[module(r[1])]["moved" if r[0].startswith("moved") else r[0]] += 1
    tot = defaultdict(int)
    md = [f"# So sánh {cfg['customer'].get('label', 'customer')} với {cfg['release'].get('label', 'release')}\n",
          f"- customer: {len(a)} file, release: {len(b)} file",
          "- `diff`: cùng file, nội dung khác | `ws-only`: chỉ khác khoảng trắng/xuống dòng | "
          "`moved`: ghép theo đường dẫn/tên khác (có thể ghép sai) | `only-customer`: release không có | "
          "`only-release`: customer không có\n",
          "## Theo module\n", "| module | " + " | ".join(cols) + " |", "|---|" + "---|" * len(cols)]
    for m in sorted(stat):
        md.append(f"| {m} | " + " | ".join(str(stat[m][c]) for c in cols) + " |")
        for c in cols:
            tot[c] += stat[m][c]
    md.append("| **tổng** | " + " | ".join(f"**{tot[c]}**" for c in cols) + " |")
    diffs = [r for r in rows if r[0].endswith("diff") and r[5] != ""]
    diffs.sort(key=lambda r: -(r[5] + r[6]))
    md += ["\n## 40 file lệch nhiều nhất\n",
           "| dòng chỉ customer | dòng chỉ release | file customer | file release | diff |", "|---|---|---|---|---|"]
    for r in diffs[:40]:
        md.append(f"| {r[5]} | {r[6]} | {r[2]} | {r[3]} | diffs/{r[7]} |")
    with open(os.path.join(out_dir, "summary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print(f"Đã ghi {out_dir}\\summary.md | files.csv | diffs\\ ({sum(1 for r in rows if r[7])} file diff)")
    print("Trạng thái:", dict(Counter(r[0] for r in rows)))


# ------------------------------------------------------------------ slice
def cmd_slice(cfg, out_dir):
    src = os.path.join(out_dir, "files.csv")
    if not os.path.isfile(src):
        sys.exit(f"chưa có {src}, chạy 'diff' trước")
    rows = list(csv.DictReader(open(src, encoding="utf-8-sig")))
    repos = cfg["release"]["repos"]
    inscope = set(cfg["scope_modules"])
    mod = lambda k: "/".join(k.split("/")[:2])
    repomods = defaultdict(set)
    for r in rows:
        if r["release_file"]:
            repomods[r["release_file"].split("/")[0]].add(mod(r["key"]))
    buckets = {r: [] for r in repos}
    outscope = []
    for r in rows:
        if r["status"] in ("same", "moved-path:same", "moved-name:same"):
            continue
        if r["release_file"]:
            buckets[r["release_file"].split("/")[0]].append(r)
        else:  # only-customer: gán cho repo release có cùng module, và module phải nằm trong phạm vi
            ok = (not inscope) or mod(r["key"]) in inscope
            owners = [x for x in repos if mod(r["key"]) in repomods[x]] if ok else []
            (buckets[owners[0]] if owners else outscope).append(r)
    sl = os.path.join(out_dir, "slices")
    os.makedirs(sl, exist_ok=True)
    for repo, rs in buckets.items():
        with open(os.path.join(sl, repo + ".csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=rows[0].keys())
            w.writeheader()
            w.writerows(rs)
        print(f"{repo:26} {len(rs):5}  {dict(Counter(r['status'] for r in rs))}")
    print("ngoài phạm vi (chỉ có ở customer):", len(outscope),
          dict(Counter(mod(r['key']) for r in outscope).most_common(10)))


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "diff", "slice"])
    ap.add_argument("--config", required=True)
    ap.add_argument("--only", help="chỉ giữ key chứa chuỗi này (vd: rfa)")
    ap.add_argument("--out", help="thư mục ghi kết quả (mặc định lấy từ config)")
    args = ap.parse_args()
    cfg = load_cfg(args.config)
    out_dir = args.out or cfg["out"]
    if args.cmd == "check":
        cmd_check(cfg)
    elif args.cmd == "diff":
        cmd_diff(cfg, args.only, out_dir)
    else:
        cmd_slice(cfg, out_dir)


if __name__ == "__main__":
    main()
