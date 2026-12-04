"""Quét nhiều repo x nhiều branch, dựng ma trận lệch chéo."""
import itertools
import threading
from concurrent.futures import ThreadPoolExecutor

from .ado_api import AdoError
from .tickets import group_by_ticket, ticket_keys


def scan_repo(ado, repo, branches, base, fetch_commits=True):
    """repo: {id,name}. Trả về dict kết quả cho 1 repo."""
    res = {"repo": repo["name"], "id": repo["id"], "found": {}, "vs_base": {},
           "matrix": {}, "conflicts": [], "errors": []}
    try:
        if base and not ado.branch_sha(repo["id"], base):
            res["errors"].append(f"Không có branch base '{base}'")
            base = None
        for b in branches:
            res["found"][b] = bool(ado.branch_sha(repo["id"], b))
    except AdoError as e:
        res["errors"].append(str(e))
        return res

    have = [b for b in branches if res["found"].get(b)]
    res["matrix"] = {a: {b: None for b in branches} for a in branches}
    for a in have:
        for b in have:
            res["matrix"][a][b] = 0

    # ma trận chéo: matrix[A][B] = số commit A có mà B chưa có
    common = set()  # ứng viên điểm gốc chung (commonCommit của từng cặp)
    for a, b in itertools.combinations(have, 2):
        try:
            d = ado.diff(repo["id"], a, b, top=1, want_files=False)  # chỉ cần count
            res["matrix"][b][a] = d["ahead"]
            res["matrix"][a][b] = d["behind"]
            if d.get("commonCommit"):
                common.add(d["commonCommit"])
        except AdoError as e:
            res["errors"].append(f"{a} vs {b}: {e}")

    # danh sách commit lệch: commits[A][B] = commit A có mà B chưa có
    if fetch_commits:
        res["commits"] = {}
        for a in have:
            for b in have:
                n = res["matrix"][a][b]
                if a != b and n:
                    try:
                        lst = ado.commits_only_in(repo["id"], a, b, expected=n)
                        res["commits"].setdefault(a, {})[b] = lst
                        if len(lst) != n:
                            res["errors"].append(
                                f"Lệch số liệu {a} vs {b}: ô = {n} nhưng list = {len(lst)} commit")
                    except AdoError as e:
                        res["errors"].append(f"commit {a} vs {b}: {e}")

        _enrich_with_prs(ado, repo, res)
        _build_ticket_view(res, branches, have)

    # mỗi branch so với base + file đổi
    files_by_branch = {}
    base_type = "branch"
    res["base_info"] = {"auto": False, "ref": base}
    if not base and len(have) >= 2:
        sha = _find_common_base(ado, repo["id"], have, common)
        if sha:
            base, base_type = sha, "commit"
            res["base_info"] = {"auto": True, "ref": sha}
        else:
            res["errors"].append("Không nhập Base và không tự tìm được điểm gốc chung của các branch, "
                                 "nên không tính được file xung đột")
    if base:
        for b in have:
            try:
                d = ado.diff(repo["id"], base, b, base_type=base_type)
                res["vs_base"][b] = {"ahead": d["ahead"], "behind": d["behind"], "files": len(d["files"])}
                files_by_branch[b] = d["blobs"]
            except AdoError as e:
                res["errors"].append(f"{b} vs base: {e}")

    # File >= 2 branch cùng đổi so với base VÀ nội dung khác nhau (vùng nguy cơ conflict thật).
    # Cùng đổi nhưng nội dung giống hệt (kế thừa chung 1 commit) thì không tính.
    owners = {}
    for b, fs in files_by_branch.items():
        for f, blob in fs.items():
            owners.setdefault(f, {})[b] = blob
    def _diverged(per):
        if len(per) < 2:
            return False
        vals = list(per.values())
        return None in vals or len(set(vals)) > 1  # thiếu thông tin thì giữ lại cho an toàn
    res["conflicts"] = sorted(
        ({"file": f, "branches": list(per)} for f, per in owners.items() if _diverged(per)),
        key=lambda x: (-len(x["branches"]), x["file"]),
    )
    return res


def _find_common_base(ado, repo_id, have, candidates):
    """Điểm gốc chung của mọi branch: trong các commonCommit từng cặp, lấy commit mà
    mọi branch đều chứa, và là commit muộn nhất. Trả về sha hoặc None."""
    def is_ancestor(x, y, y_type):
        # x là tổ tiên của y nếu x không có commit nào y chưa có
        d = ado.diff(repo_id, y, x, top=1, want_files=False, base_type=y_type, target_type="commit")
        return d["ahead"] == 0
    try:
        valid = [c for c in candidates if all(is_ancestor(c, b, "branch") for b in have)]
        if not valid:
            return None
        best = valid[0]
        for v in valid[1:]:
            if is_ancestor(best, v, "commit"):  # v muộn hơn best
                best = v
        return best
    except AdoError:
        return None


def _enrich_with_prs(ado, repo, res):
    """Work item trên ADO gắn vào PR chứ không gắn vào từng commit. Với commit chưa có ticket,
    tra PR chứa nó rồi lấy work item (và tiêu đề) của PR đó."""
    need = {}
    for per in res.get("commits", {}).values():
        for lst in per.values():
            for c in lst:
                if not ticket_keys(c):
                    need.setdefault(c["id"], []).append(c)
    if not need:
        return
    try:
        pr_of = ado.prs_for_commits(repo["id"], list(need))
        wi_of = {}
        for prs in pr_of.values():
            for pr in prs:
                if pr["id"] not in wi_of:
                    wi_of[pr["id"]] = ado.pr_workitems(repo["id"], pr["id"])
    except AdoError as e:
        res["errors"].append(f"Không tra được PR/work item cho commit chưa có ticket: {e}")
        return
    for cid, cs in need.items():
        prs = pr_of.get(cid, [])
        wis = [w for pr in prs for w in wi_of.get(pr["id"], [])]
        for c in cs:
            c["prs"] = [p["id"] for p in prs]
            if prs:
                c["prTitle"] = prs[0]["title"]
            c["workItems"] = list(dict.fromkeys((c.get("workItems") or []) + wis))


def _build_ticket_view(res, branches, have):
    """matrix_ticket[A][B] = số ticket có trong commit A-có-B-chưa-có.

    tickets[A][B] = list ticket; `both`=True nếu ticket đó cũng xuất hiện trong commit
    B-có-A-chưa-có (hai bên có commit khác nhau của cùng ticket: thường là cherry-pick
    hoặc làm dở một phần), cần soi tay.
    """
    commits = res.get("commits", {})
    res["tickets"], res["no_ticket"] = {}, {}
    res["matrix_ticket"] = {a: {b: None for b in branches} for a in branches}
    for a in have:
        res["matrix_ticket"][a][a] = 0
        for b in have:
            if a == b:
                continue
            lst = [] if res["matrix"][a][b] == 0 else commits.get(a, {}).get(b)
            if lst is None:  # lỗi khi lấy commit của cặp này
                continue
            other = commits.get(b, {}).get(a) or []
            other_keys = {k for c in other for k in ticket_keys(c)}
            groups, no_ticket = group_by_ticket(lst)
            for g in groups:
                g["both"] = g["ticket"] in other_keys
            res["tickets"].setdefault(a, {})[b] = groups
            res["no_ticket"].setdefault(a, {})[b] = no_ticket
            res["matrix_ticket"][a][b] = len(groups)


def scan(ado, repos, branches, base, progress=None, workers=4):
    """Chạy song song theo repo. progress(done, total, repo_name) tùy chọn."""
    results, total = [], len(repos)
    lock, done = threading.Lock(), [0]
    calib = _calibrate(ado, repos, branches)

    def work(r):
        out = scan_repo(ado, r, branches, base)
        with lock:
            done[0] += 1
            if progress:
                progress(done[0], total, r["name"])
        return out

    with ThreadPoolExecutor(max_workers=workers) as ex:
        for out in ex.map(work, repos):
            out["calibration"] = calib
            results.append(out)
    return results


def _calibrate(ado, repos, branches):
    """Tự xác định chiều API 1 lần trước khi quét. Trả về mô tả để hiện cho người dùng."""
    ado.diff_inverted = ado.batch_inverted = False  # không mang trạng thái từ lần quét trước
    for r in repos:
        for b in branches:
            try:
                c = ado.calibrate(r["id"], b)
            except AdoError:
                c = None
            if c:
                return {**c, "repo": r["name"], "branch": b}
    return {"error": "không hiệu chỉnh được chiều API, đang dùng mặc định (cần kiểm tra tay)"}
