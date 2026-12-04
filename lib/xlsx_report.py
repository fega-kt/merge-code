"""Xuất Excel (.xlsx): Tổng quan, 1 sheet/repo (ticket x khách), Commit lệch, File xung đột, Cảnh báo.

Cần `pip install xlsxwriter`. Không có thì import lỗi, nơi gọi tự báo và bỏ qua.
"""
import re

import xlsxwriter

HAS, LACK, PART = "✓", "✗", "◐"
NO_TICKET = "(không ticket)"


def _sheet_name(name, used):
    base = re.sub(r"[\[\]:*?/\\]", "_", name)[:31] or "repo"
    n, i = base, 2
    while n.lower() in used:
        n = f"{base[:28]}_{i}"
        i += 1
    used.add(n.lower())
    return n


def _presence(r, branches):
    """Trả về (rows, no_ticket_counts). rows: list dict theo ticket, kèm trạng thái từng khách.

    Khách X "có" ticket T nếu T nằm trong commit X-có-mà-Y-chưa-có với Y nào đó,
    "thiếu" nếu T nằm trong commit Y-có-mà-X-chưa-có. Cả hai -> một phần (◐).
    """
    info = {}
    for a, per in (r.get("tickets") or {}).items():
        for b, groups in per.items():
            for g in groups:
                t = info.setdefault(g["ticket"], {"title": g["title"], "has": set(), "lack": set(), "commits": set()})
                t["has"].add(a)
                t["lack"].add(b)
                t["commits"].update(c["id"] for c in g["commits"])
    rows = []
    for tk, t in info.items():
        cells = {}
        for b in branches:
            if not r["found"].get(b):
                cells[b] = "–"
            elif b in t["has"] and b in t["lack"]:
                cells[b] = PART
            elif b in t["has"]:
                cells[b] = HAS
            elif b in t["lack"]:
                cells[b] = LACK
            else:
                cells[b] = "?"  # không thấy ticket trong lần so sánh nào có branch này: dữ liệu thiếu
        rows.append({"ticket": tk, "title": t["title"], "cells": cells, "n_commit": len(t["commits"]),
                     "n_has": sum(1 for v in cells.values() if v == HAS),
                     "n_lack": sum(1 for v in cells.values() if v == LACK)})
    # nhiều khách thiếu nhất lên đầu
    rows.sort(key=lambda x: (-x["n_lack"], -x["n_commit"], x["ticket"]))
    nt = {}
    for a, per in (r.get("no_ticket") or {}).items():
        ids = {c["id"] for lst in per.values() for c in lst}
        if ids:
            nt[a] = len(ids)
    return rows, nt


def write_xlsx(path, results, branches, base, project_url="", mode="ticket"):
    wb = xlsxwriter.Workbook(path, {"in_memory": True})
    pu = (project_url or "").rstrip("/")
    f = {
        "h": wb.add_format({"bold": True, "bg_color": "#1F2937", "font_color": "#FFFFFF", "border": 1,
                            "align": "center", "valign": "vcenter", "text_wrap": True}),
        "t": wb.add_format({"bold": True, "font_size": 14}),
        "mut": wb.add_format({"font_color": "#6B7280", "italic": True}),
        "txt": wb.add_format({"valign": "top"}),
        "wrap": wb.add_format({"valign": "top", "text_wrap": True}),
        "c": wb.add_format({"align": "center", "valign": "top", "border": 1}),
        "num": wb.add_format({"align": "center", "valign": "top"}),
        "has": wb.add_format({"bg_color": "#C6EFCE", "font_color": "#006100", "align": "center", "valign": "top", "border": 1}),
        "lack": wb.add_format({"bg_color": "#FFC7CE", "font_color": "#9C0006", "align": "center", "valign": "top", "border": 1, "bold": True}),
        "part": wb.add_format({"bg_color": "#FFEB9C", "font_color": "#7F6000", "align": "center", "valign": "top", "border": 1}),
        "na": wb.add_format({"bg_color": "#E5E7EB", "font_color": "#6B7280", "align": "center", "valign": "top", "border": 1}),
        "link": wb.add_format({"font_color": "#2563EB", "underline": 1, "valign": "top"}),
        "diag": wb.add_format({"bg_color": "#F3F4F6", "align": "center", "border": 1}),
        "rowh": wb.add_format({"bold": True, "bg_color": "#F3F4F6", "border": 1}),
        "warn": wb.add_format({"font_color": "#9C0006", "valign": "top", "text_wrap": True}),
    }
    fmt_of = {HAS: f["has"], LACK: f["lack"], PART: f["part"], "–": f["na"], "?": f["na"]}
    used = set()

    # ---------- Tổng quan ----------
    ov = wb.add_worksheet(_sheet_name("Tổng quan", used))
    ov.write(0, 0, "Tổng quan lệch branch", f["t"])
    unit = "ticket" if mode == "ticket" else "commit"
    ov.write(1, 0, f"Base: {base or '-'}  ·  Ô [hàng X][cột Y] = số {unit} X còn thiếu so với Y (Y có mà X chưa có)", f["mut"])
    ov.set_column(0, 0, 26)
    ov.set_column(1, len(branches), 12)
    row = 3
    for r in results:
        m = r["matrix_ticket"] if mode == "ticket" and r.get("matrix_ticket") else r["matrix"]
        ov.write(row, 0, r["repo"], f["t"])
        rows_p, nt = _presence(r, branches)
        ov.write(row, len(branches) + 2, f"{len(rows_p)} ticket lệch · {sum(nt.values()) if nt else 0} commit không ticket", f["mut"])
        row += 1
        ov.write(row, 0, "thiếu \\ so với", f["h"])
        for j, a in enumerate(branches):
            ov.write(row, 1 + j, a, f["h"])
        first = row + 1
        for i, b in enumerate(branches):
            ov.write(first + i, 0, b, f["rowh"])
            for j, a in enumerate(branches):
                v = m.get(a, {}).get(b)
                if a == b:
                    ov.write(first + i, 1 + j, "–", f["diag"])
                elif v is None:
                    ov.write(first + i, 1 + j, "n/a", f["na"])
                else:
                    ov.write_number(first + i, 1 + j, v, f["c"])
        ov.conditional_format(first, 1, first + len(branches) - 1, len(branches), {
            "type": "2_color_scale", "min_type": "num", "min_value": 0, "min_color": "#FFFFFF", "max_color": "#F87171"})
        row = first + len(branches) + 2

    # ---------- 1 sheet / repo ----------
    commit_rows = {}  # (repo, id) -> dict
    for r in results:
        name = _sheet_name(r["repo"], used)
        ws = wb.add_worksheet(name)
        rows_p, nt = _presence(r, branches)
        heads = ["Ticket", "Tiêu đề"] + list(branches) + ["Số branch có", "Số branch thiếu", "Số commit"]
        ws.set_row(0, 30)
        for j, h in enumerate(heads):
            ws.write(0, j, h, f["h"])
        ws.set_column(0, 0, 12)
        ws.set_column(1, 1, 60)
        ws.set_column(2, 1 + len(branches), 10)
        ws.set_column(2 + len(branches), 4 + len(branches), 12)
        n = 1
        for t in rows_p:
            if pu:
                ws.write_url(n, 0, f"{pu}/_workitems/edit/{t['ticket']}", f["link"], t["ticket"])
            else:
                ws.write(n, 0, t["ticket"], f["txt"])
            ws.write(n, 1, t["title"], f["wrap"])
            for j, b in enumerate(branches):
                v = t["cells"][b]
                ws.write(n, 2 + j, v, fmt_of.get(v, f["c"]))
            ws.write_number(n, 2 + len(branches), t["n_has"], f["num"])
            ws.write_number(n, 3 + len(branches), t["n_lack"], f["num"])
            ws.write_number(n, 4 + len(branches), t["n_commit"], f["num"])
            n += 1
        if nt:
            ws.write(n, 0, NO_TICKET, f["txt"])
            ws.write(n, 1, "Số commit không ticket mà khách đó có (xem sheet Commit lệch)", f["mut"])
            for j, b in enumerate(branches):
                ws.write(n, 2 + j, nt.get(b, ""), f["c"])
            n += 1
        ws.freeze_panes(1, 2)
        ws.autofilter(0, 0, max(n - 1, 1), 4 + len(branches))
        ws.write(n + 1, 1, f"{HAS} có · {LACK} thiếu · {PART} có một phần (2 bên có commit khác nhau, cần soi tay) · "
                           "– branch không tồn tại · ? không xác định (dữ liệu thiếu, xem sheet Cảnh báo)", f["mut"])

        # gom commit cho sheet "Commit lệch"
        for a, per in (r.get("commits") or {}).items():
            for b, lst in per.items():
                for c in lst:
                    e = commit_rows.setdefault((r["repo"], c["id"]), {"c": c, "repo": r["repo"], "has": set(), "lack": set()})
                    e["has"].add(a)
                    e["lack"].add(b)

    # ---------- Commit lệch ----------
    cs = wb.add_worksheet(_sheet_name("Commit lệch", used))
    from .tickets import ticket_keys
    heads = ["Repo", "Ticket", "PR", "Commit", "Ngày", "Tác giả", "Nội dung", "Có ở", "Thiếu ở"]
    cs.set_row(0, 24)
    for j, h in enumerate(heads):
        cs.write(0, j, h, f["h"])
    for j, w in enumerate([22, 14, 9, 10, 11, 22, 70, 22, 22]):
        cs.set_column(j, j, w)
    n = 1
    for (repo, _), e in sorted(commit_rows.items(), key=lambda kv: (kv[0][0], kv[1]["c"]["date"]), reverse=False):
        c = e["c"]
        cs.write(n, 0, repo, f["txt"])
        cs.write(n, 1, " ".join(ticket_keys(c)), f["txt"])
        prs = c.get("prs") or []
        if prs and pu:
            cs.write_url(n, 2, f"{pu}/_git/{repo}/pullrequest/{prs[0]}", f["link"], str(prs[0]))
        else:
            cs.write(n, 2, " ".join(map(str, prs)), f["txt"])
        if pu:
            cs.write_url(n, 3, f"{pu}/_git/{repo}/commit/{c['id']}", f["link"], c["id"][:8])
        else:
            cs.write(n, 3, c["id"][:8], f["txt"])
        cs.write(n, 4, c["date"], f["txt"])
        cs.write(n, 5, c["author"], f["txt"])
        cs.write(n, 6, c["subject"], f["wrap"])
        cs.write(n, 7, ", ".join(sorted(e["has"])), f["wrap"])
        cs.write(n, 8, ", ".join(sorted(e["lack"])), f["wrap"])
        n += 1
    cs.freeze_panes(1, 0)
    cs.autofilter(0, 0, max(n - 1, 1), len(heads) - 1)

    # ---------- File xung đột ----------
    fx = wb.add_worksheet(_sheet_name("File xung đột", used))
    for j, h in enumerate(["Repo", "File", "Số branch sửa", "Branch", "Base dùng để so"]):
        fx.write(0, j, h, f["h"])
    fx.set_column(0, 0, 22); fx.set_column(1, 1, 80); fx.set_column(2, 2, 12); fx.set_column(3, 3, 40)
    fx.set_column(4, 4, 34)
    n = 1
    for r in results:
        bi = r.get("base_info") or {}
        if bi.get("auto"):
            base_txt = f"{bi['ref'][:8]} (tự tìm: điểm gốc chung)"
        else:
            base_txt = bi.get("ref") or ""
        if not r["conflicts"]:
            why = ("Không có file nào bị các branch sửa theo hướng khác nhau" if base_txt
                   else "Không tính được: chưa nhập Base và không tự tìm được điểm gốc chung")
            fx.write(n, 0, r["repo"], f["txt"]); fx.write(n, 1, why, f["mut"]); fx.write(n, 4, base_txt, f["txt"])
            n += 1
        for c in r["conflicts"]:
            fx.write(n, 0, r["repo"], f["txt"]); fx.write(n, 1, c["file"], f["txt"])
            fx.write_number(n, 2, len(c["branches"]), f["num"]); fx.write(n, 3, ", ".join(c["branches"]), f["txt"])
            fx.write(n, 4, base_txt, f["txt"])
            n += 1
    fx.freeze_panes(1, 0)
    fx.autofilter(0, 0, max(n - 1, 1), 4)

    # ---------- Cảnh báo ----------
    wn = wb.add_worksheet(_sheet_name("Cảnh báo", used))
    for j, h in enumerate(["Repo", "Nội dung"]):
        wn.write(0, j, h, f["h"])
    wn.set_column(0, 0, 22); wn.set_column(1, 1, 120)
    n = 1
    for r in results:
        for e in r["errors"]:
            wn.write(n, 0, r["repo"], f["txt"]); wn.write(n, 1, e, f["warn"]); n += 1
        cal = r.get("calibration") or {}
        if cal.get("error") and r is results[0]:
            wn.write(n, 0, "(chung)", f["txt"]); wn.write(n, 1, cal["error"], f["warn"]); n += 1
    wn.freeze_panes(1, 0)
    wb.close()
    return path
