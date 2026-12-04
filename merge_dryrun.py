#!/usr/bin/env python3
"""Merge thử (dry-run) để đo số conflict thật. Không push, không sửa branch nào.

  python merge_dryrun.py --root D:\\project [--config config.json] [--start <branch>] [--no-fetch]

Cần: bản clone của từng repo tại <root>/<tên repo>, và git trong PATH.
Repo + branch lấy từ config.json (file mà tool quét ghi sau mỗi lần quét), hoặc --repos / --branches.

Cách làm (an toàn):
  * Mọi thao tác chạy trong một git worktree tạm, trạng thái detached HEAD, xoá sau khi xong.
    Không tạo branch, không push. (Chỉ có `git fetch` đọc từ remote, tắt bằng --no-fetch.)
  * Với mỗi repo: chọn branch xuất phát (mặc định = branch thiếu ít commit nhất so với các branch kia),
    rồi đo 2 con số cho từng branch còn lại:
      - độc lập : merge riêng branch đó vào branch xuất phát -> số file conflict.
      - tích luỹ: merge lần lượt (từ branch lệch ít đến nhiều) vào cùng một bản. Conflict được tự giải
                  bằng "lấy bên đang gộp vào" chỉ để đi tiếp, nên đây là ước lượng, không phải kết quả
                  merge cuối cùng.
"""
import argparse
import csv
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.abspath(__file__))
IDENT = ["-c", "user.name=dryrun", "-c", "user.email=dryrun@localhost",
         "-c", "rerere.enabled=false", "-c", "core.longpaths=true", "-c", "commit.gpgsign=false"]


def git(args, cwd, check=False):
    p = subprocess.run(["git"] + IDENT + args, cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {(p.stderr or p.stdout).strip()[:300]}")
    return p


def has_ref(repo, ref):
    return git(["rev-parse", "--verify", "--quiet", ref + "^{commit}"], repo).returncode == 0


def count(repo, rng):
    p = git(["rev-list", "--count", rng], repo)
    return int(p.stdout.strip() or 0) if p.returncode == 0 else 0


def unmerged(wt):
    out = git(["diff", "--name-only", "--diff-filter=U"], wt).stdout
    return sorted({l.strip() for l in out.splitlines() if l.strip()})


def abort_merge(wt):
    if git(["merge", "--abort"], wt).returncode != 0:
        git(["reset", "--hard", "HEAD"], wt)


_HUNK = re.compile(
    r"^<<<<<<< [^\n]*\n(.*?)^(?:\|\|\|\|\|\|\| [^\n]*\n.*?)?=======\n(.*?)^>>>>>>> [^\n]*\n",
    re.S | re.M)


def _cut(t, max_lines):
    rows = t.rstrip("\n").split("\n")
    return "\n".join(rows[:max_lines]) + ("\n…" if len(rows) > max_lines else "")


def conflict_hunks(wt, files, max_files=60, max_hunks=10, max_lines=40):
    """Đọc các đoạn conflict (<<<<<<< ... ======= ... >>>>>>>) của từng file trong worktree.
    ours = bản đã có trước đó, theirs = bản branch đang gộp vào. Cắt ngắn để payload gọn."""
    out = {}
    for f in files[:max_files]:
        path = os.path.join(wt, f)
        try:
            if os.path.getsize(path) > 2_000_000:
                out[f] = {"note": "file quá lớn, không hiển thị", "hunks": []}
                continue
            with open(path, encoding="utf-8", errors="strict") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError):
            out[f] = {"note": "file nhị phân hoặc đã bị xoá ở một bên", "hunks": []}
            continue
        found = list(_HUNK.finditer(text))
        hunks = [{"line": text.count("\n", 0, m.start()) + 1,
                  "ours": _cut(m.group(1), max_lines), "theirs": _cut(m.group(2), max_lines)}
                 for m in found[:max_hunks]]
        out[f] = {"hunks": hunks, "total": len(found)}
    return out


def pick_start(repo, refs):
    """Branch thiếu ít nhất: tổng số commit mà các branch khác có còn nó chưa có."""
    miss = {a: sum(count(repo, f"{a}..{b}") for b in refs if b != a) for a in refs}
    return min(miss, key=lambda a: (miss[a], a)), miss


def run_repo(name, repo, branches, start, fetch, log):
    res = {"repo": name, "start": None, "rows": [], "notes": [], "miss": {}}
    if not os.path.isdir(os.path.join(repo, ".git")) and not os.path.isfile(os.path.join(repo, ".git")):
        res["notes"].append(f"Không thấy bản clone tại {repo}")
        return res
    if fetch and git(["fetch", "--prune", "origin"], repo).returncode != 0:
        res["notes"].append("git fetch lỗi, dùng dữ liệu local hiện có")
    refs = {}
    for b in branches:
        r = f"origin/{b}"
        if has_ref(repo, r):
            refs[b] = r
        else:
            res["notes"].append(f"Không có branch {b}")
    if len(refs) < 2:
        res["notes"].append("Cần ít nhất 2 branch có mặt để merge thử")
        return res

    names = list(refs)
    if start and start in refs:
        s, miss = start, {}
    else:
        if start:
            res["notes"].append(f"Branch xuất phát '{start}' không có, tự chọn")
        s, miss = pick_start(repo, [refs[b] for b in names])
        s = next(b for b in names if refs[b] == s)
        res["miss"] = {next(b for b in names if refs[b] == k): v for k, v in miss.items()}
    res["start"] = s
    others = sorted((b for b in names if b != s), key=lambda b: (count(repo, f"{refs[s]}..{refs[b]}"), b))

    wt = tempfile.mkdtemp(prefix="dryrun-")
    try:
        git(["worktree", "add", "--detach", wt, refs[s]], repo, check=True)
        # 1) độc lập: mỗi branch merge riêng vào branch xuất phát
        indep = {}
        for b in others:
            git(["merge", "--no-commit", "--no-ff", refs[b]], wt)
            indep[b] = unmerged(wt)
            abort_merge(wt)
        # 2) tích luỹ
        for b in others:
            row = {"branch": b, "commits": count(wt, f"HEAD..{refs[b]}"),
                   "indep": indep[b], "cum": [], "ok": True}
            git(["merge", "--no-commit", "--no-ff", refs[b]], wt)
            row["cum"] = unmerged(wt)
            row["detail"] = conflict_hunks(wt, row["cum"])
            abort_merge(wt)
            p = git(["merge", "-X", "theirs", "--no-edit", "--no-ff", refs[b]], wt)
            if p.returncode != 0:  # còn conflict kiểu xoá/sửa, nhị phân: lấy hết bên đang gộp để đi tiếp
                for f in unmerged(wt):
                    if git(["checkout", "--theirs", "--", f], wt).returncode != 0:
                        git(["rm", "-f", "--", f], wt)
                git(["add", "-A"], wt)
                q = git(["commit", "--no-edit"], wt)
                if q.returncode != 0:
                    row["ok"] = False
                    res["notes"].append(f"{b}: không đi tiếp được sau khi tự giải conflict, dừng tích luỹ")
                    abort_merge(wt)
                    res["rows"].append(row)
                    break
            res["rows"].append(row)
            log(f"  {name}: {b} -> độc lập {len(indep[b])}, tích luỹ {len(row['cum'])}")
    finally:
        git(["worktree", "remove", "--force", wt], repo)
        shutil.rmtree(wt, ignore_errors=True)
        git(["worktree", "prune"], repo)
    return res


def csv_rows(results):
    rows = [["repo", "branch_xuat_phat", "branch_gop_vao", "so_commit_mang_vao",
             "conflict_doc_lap", "conflict_tich_luy", "file_conflict_tich_luy"]]
    for r in results:
        for x in r["rows"]:
            rows.append([r["repo"], r["start"], x["branch"], x["commits"], len(x["indep"]),
                         len(x["cum"]), "; ".join(x["cum"])])
    return rows


def to_markdown(results):
    out = ["# Merge thử: số conflict thật", "",
           "Không push, không sửa branch nào. **Độc lập** = merge riêng branch đó vào branch xuất phát. "
           "**Tích luỹ** = merge lần lượt (lệch ít -> nhiều); conflict được tự giải chỉ để đi tiếp nên đây là ước lượng.", "",
           "| Repo | Xuất phát | Tổng conflict độc lập | Tổng conflict tích luỹ |", "|---|---|---|---|"]
    for r in results:
        out.append(f"| {r['repo']} | {r['start'] or '-'} | {sum(len(x['indep']) for x in r['rows'])} | "
                   f"{sum(len(x['cum']) for x in r['rows'])} |")
    for r in results:
        out += ["", f"## {r['repo']}", ""]
        out += [f"- ⚠ {n}" for n in r["notes"]]
        if r["miss"]:
            out.append("- Thiếu so với các branch khác (tổng commit): " +
                       ", ".join(f"{k}={v}" for k, v in sorted(r["miss"].items(), key=lambda kv: kv[1])))
        if r["rows"]:
            out += ["", f"Xuất phát: **{r['start']}**", "",
                    "| Branch gộp vào | Commit mang vào | Conflict độc lập | Conflict tích luỹ |", "|---|---|---|---|"]
            for x in r["rows"]:
                out.append(f"| {x['branch']} | {x['commits']} | {len(x['indep'])} | {len(x['cum'])} |")
            for x in r["rows"]:
                if x["cum"]:
                    out += ["", f"<details><summary>{x['branch']}: {len(x['cum'])} file conflict (tích luỹ)</summary>", ""]
                    out += [f"- `{f}`" for f in x["cum"][:200]] + ["", "</details>"]
    return "\n".join(out) + "\n"


def write_reports(results, outdir):
    os.makedirs(outdir, exist_ok=True)
    cp = os.path.join(outdir, "merge-dryrun.csv")
    with open(cp, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(csv_rows(results))
    mp = os.path.join(outdir, "merge-dryrun.md")
    with open(mp, "w", encoding="utf-8") as f:
        f.write(to_markdown(results))
    return [cp, mp]


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, help="thư mục chứa các bản clone (mỗi repo một thư mục cùng tên)")
    ap.add_argument("--config", default=os.path.join(ROOT, "config.json"))
    ap.add_argument("--repos", nargs="*", help="ghi đè danh sách repo")
    ap.add_argument("--branches", nargs="*", help="ghi đè danh sách branch")
    ap.add_argument("--start", help="branch xuất phát (mặc định tự chọn branch thiếu ít nhất)")
    ap.add_argument("--no-fetch", action="store_true", help="không git fetch")
    a = ap.parse_args()
    try:
        with open(a.config, encoding="utf-8") as f:
            cfg = json.load(f)
    except (OSError, ValueError):
        cfg = {}
    repos, branches = a.repos or cfg.get("repos"), a.branches or cfg.get("branches")
    if not repos or not branches:
        sys.exit("Thiếu repo/branch: quét trên UI trước (ghi config.json) hoặc truyền --repos/--branches")
    if shutil.which("git") is None:
        sys.exit("Không tìm thấy git trong PATH")
    results = []
    for n in repos:
        print(f"[{len(results) + 1}/{len(repos)}] {n}", file=sys.stderr)
        results.append(run_repo(n, os.path.join(a.root, n), branches, a.start, not a.no_fetch,
                                lambda m: print(m, file=sys.stderr)))
    print("Đã ghi:", *write_reports(results, os.path.join(ROOT, "report")))


if __name__ == "__main__":
    main()
