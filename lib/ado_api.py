"""Client REST tối giản cho Azure DevOps Server (on-prem). Chỉ đọc, chỉ dùng stdlib."""
import base64
import http.client
import json
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_PROJECT_URL = "https://ado.sharepoint.vn/Projects/2024-FAN-EofficeV4"
# Các project có thể chọn trên UI (cùng collection, dùng chung PAT)
KNOWN_PROJECTS = [
    DEFAULT_PROJECT_URL,
    "https://ado.sharepoint.vn/Projects/FX_NGO-Devs-v2",
]


class AdoError(Exception):
    pass


class Ado:
    def __init__(self, pat, project_url=DEFAULT_PROJECT_URL, api_version="5.1", verify_ssl=True):
        if not pat:
            raise AdoError("Thiếu PAT (đặt biến môi trường ADO_PAT hoặc nhập trên UI)")
        self.project_url = project_url.rstrip("/")
        self.api_version = api_version
        token = base64.b64encode((":" + pat).encode()).decode()
        self._headers = {"Authorization": "Basic " + token, "Accept": "application/json"}
        self._ctx = None if verify_ssl else ssl._create_unverified_context()

    # ---- low level -------------------------------------------------------
    def _request(self, method, path, params=None, body=None):
        q = dict(params or {})
        q["api-version"] = self.api_version
        url = f"{self.project_url}/_apis/{path}?{urllib.parse.urlencode(q)}"
        data = None
        headers = dict(self._headers)
        if body is not None:
            data = json.dumps(body).encode()
            headers["Content-Type"] = "application/json"
        last = None
        for attempt in range(3):
            req = urllib.request.Request(url, data=data, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=60, context=self._ctx) as r:
                    return json.loads(r.read().decode("utf-8") or "{}")
            except urllib.error.HTTPError as e:
                msg = e.read().decode("utf-8", "replace")[:300]
                if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                    time.sleep(1.5 * (attempt + 1))
                    last = f"HTTP {e.code}"
                    continue
                if e.code in (401, 203):
                    raise AdoError("PAT sai hoặc hết hạn (HTTP %s)" % e.code)
                raise AdoError(f"HTTP {e.code} {method} {path}: {msg}")
            except (urllib.error.URLError, OSError, http.client.HTTPException) as e:
                last = str(getattr(e, "reason", e))
                if attempt < 2:
                    time.sleep(1.5)
                    continue
        raise AdoError(f"Không kết nối được ADO: {last}")

    # ---- api -------------------------------------------------------------
    def list_repos(self):
        data = self._request("GET", "git/repositories")
        return sorted(
            ({"id": r["id"], "name": r["name"], "defaultBranch": r.get("defaultBranch", "")}
             for r in data.get("value", []) if not r.get("isDisabled")),
            key=lambda r: r["name"].lower(),
        )

    def branch_sha(self, repo, branch):
        """Trả về SHA của branch hoặc None nếu không tồn tại."""
        data = self._request("GET", f"git/repositories/{repo}/refs", {"filter": f"heads/{branch}"})
        for ref in data.get("value", []):
            if ref["name"] == f"refs/heads/{branch}":
                return ref["objectId"]
        return None

    def tip_commits(self, repo, branch, n=2):
        """n commit mới nhất của branch (mới -> cũ), dùng để tự hiệu chỉnh chiều API."""
        d = self._request("GET", f"git/repositories/{repo}/commits", {
            "searchCriteria.itemVersion.version": branch,
            "searchCriteria.itemVersion.versionType": "branch",
            "searchCriteria.$top": n,
        })
        return [c["commitId"] for c in d.get("value", [])]

    def calibrate(self, repo, branch):
        """Xác định chiều thật của diffs/commits và commitsbatch bằng cặp T (mới) / P (cha).

        Trả về dict {diff_inverted, batch_inverted} hoặc None nếu không đủ dữ liệu.
        Với T,P: T có 1 commit P chưa có; P có 0 commit T chưa có.
        """
        ids = self.tip_commits(repo, branch, 2)
        if len(ids) < 2:
            return None
        t, p = ids
        d = self._request("GET", f"git/repositories/{repo}/diffs/commits", {
            "baseVersion": p, "baseVersionType": "commit",
            "targetVersion": t, "targetVersionType": "commit", "$top": 1})
        ahead, behind = d.get("aheadCount", 0), d.get("behindCount", 0)
        if (ahead, behind) == (1, 0):
            diff_inv = False
        elif (ahead, behind) == (0, 1):
            diff_inv = True
        else:
            return None
        body = {"itemVersion": {"version": t, "versionType": "commit"},
                "compareVersion": {"version": p, "versionType": "commit"}, "$top": 10}
        got = self._request("POST", f"git/repositories/{repo}/commitsbatch", body=body).get("value", [])
        if len(got) == 1:
            batch_inv = False
        elif len(got) == 0:
            batch_inv = True
        else:
            return None
        self.diff_inverted, self.batch_inverted = diff_inv, batch_inv
        return {"diff_inverted": diff_inv, "batch_inverted": batch_inv}

    diff_inverted = False
    batch_inverted = False

    def diff(self, repo, base, target, top=2000, want_files=True, base_type="branch", target_type="branch"):
        """So sánh 2 branch. Trả về dict: ahead, behind, commonCommit, files.

        ahead  = số commit target có mà base chưa có
        behind = số commit base có mà target chưa có
        files  = {path: changeType} đổi từ base -> target (đã phân trang)
        """
        files, blobs, skip, first = {}, {}, 0, None
        while True:
            d = self._request("GET", f"git/repositories/{repo}/diffs/commits", {
                "baseVersion": base, "baseVersionType": base_type,
                "targetVersion": target, "targetVersionType": target_type,
                "$top": top, "$skip": skip,
            })
            first = first or d
            for c in d.get("changes", []):
                item = c.get("item", {})
                if not item.get("isFolder"):
                    files[item.get("path")] = c.get("changeType")
                    # nội dung file ở branch đích (None nếu server không trả / file bị xoá)
                    blobs[item.get("path")] = item.get("objectId") or (
                        "deleted" if "delete" in str(c.get("changeType", "")).lower() else None)
            if not want_files or d.get("allChangesIncluded", True) or not d.get("changes"):
                break
            skip += top
        ahead, behind = first.get("aheadCount", 0), first.get("behindCount", 0)
        if self.diff_inverted:
            ahead, behind = behind, ahead
        return {
            "ahead": ahead,
            "behind": behind,
            "commonCommit": first.get("commonCommit"),
            "files": files,
            "blobs": blobs,
        }

    def prs_for_commits(self, repo, commit_ids, batch=50):
        """{commit_id: [{id, title}]}: các PR có chứa commit đó."""
        out = {}
        for i in range(0, len(commit_ids), batch):
            body = {"queries": [{"items": commit_ids[i:i + batch], "type": "commit"}]}
            d = self._request("POST", f"git/repositories/{repo}/pullrequestquery", body=body)
            for res in d.get("results", []):
                for cid, prs in res.items():
                    out[cid] = [{"id": p["pullRequestId"], "title": p.get("title", "")} for p in prs]
        return out

    def pr_workitems(self, repo, pr_id):
        d = self._request("GET", f"git/repositories/{repo}/pullRequests/{pr_id}/workitems")
        return [str(w["id"]) for w in d.get("value", [])]

    def commits_only_in(self, repo, branch, other, expected=None, page=500, limit=20000):
        """Các commit có ở `branch` mà `other` chưa có. Tự phân trang cho tới khi hết
        (hoặc đủ `expected` commit nếu đã biết số lượng từ diffs/commits)."""
        if self.batch_inverted:
            branch, other = other, branch
        out, skip, seen = [], 0, set()
        while len(out) < limit:
            body = {
                "itemVersion": {"version": branch, "versionType": "branch"},
                "compareVersion": {"version": other, "versionType": "branch"},
                "$top": page, "$skip": skip, "includeWorkItems": True,
            }
            data = self._request("POST", f"git/repositories/{repo}/commitsbatch", body=body)
            got = data.get("value", [])
            got = [c for c in got if c["commitId"] not in seen]
            if not got:  # hết dữ liệu, hoặc server bỏ qua $skip và trả lại trang cũ
                break
            for c in got:
                seen.add(c["commitId"])
                out.append({
                    "id": c["commitId"],
                    "author": c.get("author", {}).get("name", ""),
                    "date": c.get("author", {}).get("date", "")[:10],
                    "subject": (c.get("comment") or "").splitlines()[0] if c.get("comment") else "",
                    "workItems": [w.get("id") for w in c.get("workItems", [])],
                })
            skip += len(got)  # server có thể trả ít hơn $top, nên cộng theo số thực nhận
            if expected is not None and len(out) >= expected:
                break
        return out
