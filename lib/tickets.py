"""Gom commit theo ticket (work item).

Ticket của 1 commit = work item gắn trên commit ∪ số trong message
(`#118332`, `AB#123`, `Bug 116902`, `Task 118303`...). Số PR (`PR #37318`, `Merged PR 38441`)
không phải ticket nên bị loại trước khi dò. Commit không có ticket được gom riêng.
"""
import re

_PR = re.compile(r"\bPR\s*#?\s*\d+", re.I)
_PATTERNS = [
    re.compile(r"(?<![\w&])#(\d{3,})"),
    re.compile(r"\b(?:Bug|Task|PBI|Issue|Feature|Epic|User Story|WI|Work ?item)\s*#?(\d{3,})", re.I),
]
_MERGED_PR = re.compile(r"^Merged PR \d+:\s*", re.I)


def ticket_keys(commit):
    """Danh sách ticket thật của commit (có thể rỗng)."""
    keys = [str(w) for w in commit.get("workItems") or []]
    text = _PR.sub("", commit.get("subject", "") + " " + commit.get("prTitle", ""))
    for rx in _PATTERNS:
        keys += rx.findall(text)
    seen, out = set(), []
    for k in keys:
        if k not in seen:
            seen.add(k)
            out.append(k)
    return out


def group_by_ticket(commits):
    """Trả về (groups, no_ticket). groups giữ thứ tự xuất hiện đầu tiên (mới nhất trước)."""
    groups, no_ticket = {}, []
    for c in commits:
        keys = ticket_keys(c)
        if not keys:
            no_ticket.append(c)
        for k in keys:
            g = groups.setdefault(k, {"ticket": k, "title": "", "commits": []})
            g["commits"].append(c)
    for g in groups.values():
        g["title"] = _MERGED_PR.sub("", g["commits"][0]["subject"])
    return list(groups.values()), no_ticket
