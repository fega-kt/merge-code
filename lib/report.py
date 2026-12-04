"""Xuất kết quả quét ra Markdown và CSV. mode = "ticket" (mặc định) hoặc "commit"."""
import csv
import os

from .tickets import ticket_keys

MODES = ("ticket", "commit")


def _matrix(r, mode):
    return r.get("matrix_ticket") if mode == "ticket" and r.get("matrix_ticket") else r["matrix"]


def _unit(mode):
    return "ticket" if mode == "ticket" else "commit"


def _commit_line(c):
    wi = " " + " ".join(f"#{w}" for w in c["workItems"]) if c.get("workItems") else ""
    return f"`{c['id'][:8]}` {c['date']} {c['author']} — {c['subject'].replace('|', chr(92) + '|')}{wi}"


def to_markdown(results, branches, base, mode="ticket"):
    u = _unit(mode)
    out = ["# Báo cáo lệch branch", "",
           f"Base: `{base or '-'}` · Branch: {', '.join(branches)} · Đếm theo: **{u}**", "",
           f"Ô [hàng X][cột Y] = số {u} X còn thiếu so với Y (Y có mà X chưa có). `n/a` = branch không tồn tại.", ""]
    if mode == "ticket":
        out += ["Ticket = work item gắn commit + số trong message. Commit không có ticket tính là 1 đơn vị riêng. "
                "⚠ = ticket cũng có commit khác bên kia (cherry-pick hoặc làm dở), cần soi tay.", ""]
    for r in results:
        m = _matrix(r, mode)
        out += [f"## {r['repo']}", ""]
        out += [f"- ⚠ {e}" for e in r["errors"]] + [""]
        out.append("| thiếu \\ so với | " + " | ".join(branches) + " |")
        out.append("|---|" + "---|" * len(branches))
        for b in branches:
            row = ["–" if a == b else "n/a" if m.get(a, {}).get(b) is None else str(m[a][b]) for a in branches]
            out.append(f"| **{b}** | " + " | ".join(row) + " |")
        if r["vs_base"]:
            out += ["", "So với base:", "", "| branch | ahead | behind | file đổi |", "|---|---|---|---|"]
            out += [f"| {b} | {v['ahead']} | {v['behind']} | {v['files']} |" for b, v in r["vs_base"].items()]
        if r["conflicts"]:
            out += ["", f"File nhiều khách cùng sửa ({len(r['conflicts'])}):", ""]
            out += [f"- `{c['file']}` — {', '.join(c['branches'])}" for c in r["conflicts"][:100]]
        out += ["", f"### Chi tiết lệch (theo {u})", ""]
        for a in branches:
            for b in branches:
                if a == b:
                    continue
                if mode == "ticket" and r.get("tickets"):
                    groups = r["tickets"].get(a, {}).get(b) or []
                    nt = r.get("no_ticket", {}).get(a, {}).get(b) or []
                    if groups or nt:
                        extra = f" + {len(nt)} commit không ticket" if nt else ""
                        out += [f"<details><summary><b>{a}</b> có mà <b>{b}</b> chưa có ({len(groups)} ticket{extra})</summary>", ""]
                        for g in groups:
                            warn = " ⚠" if g["both"] else ""
                            out.append(f"- **#{g['ticket']}** {g['title']}{warn} ({len(g['commits'])} commit)")
                        if nt:
                            out.append(f"- *(không ticket)* ({len(nt)} commit)")
                        out += ["", "</details>", ""]
                else:
                    lst = r.get("commits", {}).get(a, {}).get(b)
                    if lst:
                        out += [f"<details><summary><b>{a}</b> có mà <b>{b}</b> chưa có ({len(lst)} commit)</summary>", ""]
                        out += [f"- {_commit_line(c)}" for c in lst] + ["", "</details>", ""]
        out.append("")
    return "\n".join(out)


def matrix_rows(results, branches, mode="ticket"):
    head = ["repo", "branch_A (có)", "branch_B (chưa có)", f"so_{_unit(mode)}"]
    if mode == "ticket":
        head.append("so_commit_khong_ticket")
    rows = [head]
    for r in results:
        m = _matrix(r, mode)
        for a in branches:
            for b in branches:
                if a != b:
                    v = m.get(a, {}).get(b)
                    row = [r["repo"], a, b, "" if v is None else v]
                    if mode == "ticket":
                        row.append(len(r.get("no_ticket", {}).get(a, {}).get(b) or []))
                    rows.append(row)
    return rows


def commit_rows(results):
    rows = [["repo", "branch_A (có)", "branch_B (chưa có)", "commit", "ngày", "tác giả", "subject", "ticket"]]
    for r in results:
        for a, per in r.get("commits", {}).items():
            for b, lst in per.items():
                for c in lst:
                    rows.append([r["repo"], a, b, c["id"], c["date"], c["author"], c["subject"],
                                 " ".join(ticket_keys(c))])
    return rows


def ticket_rows(results):
    """1 dòng / ticket kèm số commit. Commit không ticket gom thành 1 dòng/cặp."""
    rows = [["repo", "branch_A (có)", "branch_B (chưa có)", "ticket", "tiêu đề", "so_commit",
             "cả 2 bên có commit khác nhau"]]
    for r in results:
        for a, per in r.get("tickets", {}).items():
            for b, groups in per.items():
                for g in groups:
                    rows.append([r["repo"], a, b, g["ticket"], g["title"], len(g["commits"]),
                                 "có" if g["both"] else ""])
                nt = r.get("no_ticket", {}).get(a, {}).get(b) or []
                if nt:
                    rows.append([r["repo"], a, b, "", "(không ticket)", len(nt), ""])
    return rows


def _write_csv(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)


def write_reports(results, branches, base, outdir="report", mode="ticket"):
    os.makedirs(outdir, exist_ok=True)
    md = os.path.join(outdir, "matrix.md")
    with open(md, "w", encoding="utf-8") as f:
        f.write(to_markdown(results, branches, base, mode))
    paths = [md]
    for name, rows in (("matrix.csv", matrix_rows(results, branches, mode)),
                       ("tickets.csv", ticket_rows(results)),
                       ("commits.csv", commit_rows(results))):
        p = os.path.join(outdir, name)
        _write_csv(p, rows)
        paths.append(p)
    return paths
