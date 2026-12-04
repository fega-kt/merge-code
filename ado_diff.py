#!/usr/bin/env python3
"""Tool check lệch branch khách hàng trên Azure DevOps (chỉ đọc).

  python ado_diff.py serve [--port 8765]        # mở UI chọn repo + nhập branch
  python ado_diff.py run --config config.json   # chạy CLI, ghi report/matrix.md|csv
  python ado_diff.py repos                      # liệt kê repo (kiểm tra kết nối/PAT)

PAT: biến môi trường ADO_PAT (hoặc nhập trên UI). Không lưu PAT vào file.
"""
import argparse
import csv
import io
import json
import os
import subprocess
import sys
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib.ado_api import DEFAULT_PROJECT_URL, KNOWN_PROJECTS, Ado, AdoError  # noqa: E402
from lib.report import commit_rows, matrix_rows, ticket_rows, to_markdown, write_reports  # noqa: E402
from lib.scan import scan  # noqa: E402
import merge_dryrun  # noqa: E402

ROOT = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.path.join(ROOT, "config.json")


def load_config():
    try:
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def make_ado(cfg, pat=None, project_url=None):
    return Ado(pat or os.environ.get("ADO_PAT", ""),
               project_url or cfg.get("project_url", DEFAULT_PROJECT_URL),
               cfg.get("api_version", "5.1"),
               cfg.get("verify_ssl", True))


# ------------------------------- CLI ------------------------------------
def cmd_repos(args):
    cfg = load_config()
    for r in make_ado(cfg).list_repos():
        print(r["name"])


def cmd_run(args):
    cfg = load_config()
    if args.config:
        with open(args.config, encoding="utf-8") as f:
            cfg.update(json.load(f))
    ado = make_ado(cfg)
    all_repos = {r["name"]: r for r in ado.list_repos()}
    missing = [n for n in cfg.get("repos", []) if n not in all_repos]
    if missing:
        sys.exit("Repo không tồn tại: " + ", ".join(missing))
    repos = [all_repos[n] for n in cfg["repos"]]
    branches, base = cfg["branches"], cfg.get("base")
    results = scan(ado, repos, branches, base,
                   progress=lambda d, t, n: print(f"[{d}/{t}] {n}", file=sys.stderr))
    mode = args.group_by or cfg.get("group_by", "ticket")
    paths = write_reports(results, branches, base, os.path.join(ROOT, "report"), mode)
    try:
        from lib.xlsx_report import write_xlsx
        xp = os.path.join(ROOT, "report", "branch-diff.xlsx")
        write_xlsx(xp, results, branches, base, cfg.get("project_url", DEFAULT_PROJECT_URL), mode)
        paths.append(xp)
    except ImportError:
        print("Bỏ qua Excel: chưa cài xlsxwriter (pip install xlsxwriter)", file=sys.stderr)
    print("Đã ghi:", *paths)


# ------------------------------- UI server ------------------------------
class State:
    ado = None
    project_url = None  # project đang kết nối trên UI
    repos = []
    jobs = {}
    dry = None  # job merge thử


_PICK = """\
import sys, tkinter as tk
from tkinter import filedialog
r = tk.Tk(); r.withdraw(); r.attributes('-topmost', True)
p = filedialog.askdirectory(title='Chon thu muc chua cac ban clone', initialdir=sys.argv[1] or None, mustexist=True)
sys.stdout.buffer.write(p.encode('utf-8'))
"""


def pick_folder(initial):
    """Mở hộp thoại chọn thư mục của hệ điều hành (server chạy trên máy bạn). Trả về '' nếu huỷ."""
    init = initial if initial and os.path.isdir(initial) else ""
    try:
        p = subprocess.run([sys.executable, "-c", _PICK, init], capture_output=True, timeout=300)
    except (OSError, subprocess.TimeoutExpired) as e:
        raise ValueError(f"Không mở được hộp thoại chọn thư mục: {e}")
    if p.returncode != 0:
        raise ValueError("Không mở được hộp thoại chọn thư mục (thiếu tkinter?), hãy gõ đường dẫn tay")
    return os.path.normpath(p.stdout.decode("utf-8").strip()) if p.stdout.strip() else ""


def make_handler():
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _json(self, obj, code=200):
            body = json.dumps(obj, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _body(self):
            n = int(self.headers.get("Content-Length") or 0)
            return json.loads(self.rfile.read(n) or b"{}")

        def do_GET(self):
            u = urlparse(self.path)
            q = {k: v[0] for k, v in parse_qs(u.query).items()}
            try:
                if u.path == "/":
                    with open(os.path.join(ROOT, "web", "index.html"), "rb") as f:
                        body = f.read()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                elif u.path == "/api/state":
                    cfg = load_config()
                    self._json({"hasEnvPat": bool(os.environ.get("ADO_PAT")),
                                "projectUrl": State.project_url or cfg.get("project_url", DEFAULT_PROJECT_URL),
                                "projects": KNOWN_PROJECTS,
                                "connected": State.ado is not None, "repos": State.repos,
                                "config": {k: cfg.get(k) for k in ("repos", "branches", "base")}})
                elif u.path == "/api/job":
                    j = State.jobs.get(q.get("id"))
                    self._json(j if j else {"error": "job không tồn tại"}, 200 if j else 404)
                elif u.path == "/api/export":
                    j = State.jobs.get(q.get("id"))
                    if not j or j["status"] != "done":
                        return self._json({"error": "job chưa xong"}, 400)
                    kind, mode = q.get("type"), q.get("mode", "ticket")
                    if mode not in ("ticket", "commit"):
                        mode = "ticket"
                    if kind == "xlsx":
                        try:
                            from lib.xlsx_report import write_xlsx
                        except ImportError:
                            return self._json({"error": "Thiếu thư viện: chạy  pip install xlsxwriter"}, 400)
                        buf = io.BytesIO()
                        write_xlsx(buf, j["results"], j["branches"], j["base"],
                                   State.project_url or load_config().get("project_url", DEFAULT_PROJECT_URL), mode)
                        body, name = buf.getvalue(), "branch-diff.xlsx"
                        ctype = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    elif kind == "md":
                        body, name, ctype = (to_markdown(j["results"], j["branches"], j["base"], mode).encode("utf-8"),
                                             "matrix.md", "text/markdown")
                    else:
                        rows = (commit_rows(j["results"]) if kind == "commits"
                                else ticket_rows(j["results"]) if kind == "tickets"
                                else matrix_rows(j["results"], j["branches"], mode))
                        buf = io.StringIO(newline="")
                        csv.writer(buf).writerows(rows)
                        body, name, ctype = ("﻿" + buf.getvalue()).encode("utf-8"), f"{kind}.csv", "text/csv"
                    self.send_response(200)
                    self.send_header("Content-Type", ctype + "; charset=utf-8")
                    self.send_header("Content-Disposition", f'attachment; filename="{name}"')
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                elif u.path == "/api/dryjob":
                    self._json(State.dry or {"error": "chưa chạy merge thử"}, 200 if State.dry else 404)
                elif u.path == "/api/dryexport":
                    j = State.dry
                    if not j or j["status"] != "done":
                        return self._json({"error": "merge thử chưa xong"}, 400)
                    if q.get("type") == "csv":
                        buf = io.StringIO(newline="")
                        csv.writer(buf).writerows(merge_dryrun.csv_rows(j["results"]))
                        body, name, ctype = ("﻿" + buf.getvalue()).encode("utf-8"), "merge-dryrun.csv", "text/csv"
                    else:
                        body, name, ctype = merge_dryrun.to_markdown(j["results"]).encode("utf-8"), "merge-dryrun.md", "text/markdown"
                    self.send_response(200)
                    self.send_header("Content-Type", ctype + "; charset=utf-8")
                    self.send_header("Content-Disposition", f'attachment; filename="{name}"')
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                elif u.path == "/api/commits":
                    if not State.ado:
                        return self._json({"error": "chưa kết nối"}, 400)
                    c = State.ado.commits_only_in(q["repo"], q["a"], q["b"])
                    self._json({"commits": c})
                else:
                    self._json({"error": "not found"}, 404)
            except (AdoError, KeyError) as e:
                self._json({"error": str(e)}, 400)

        def do_POST(self):
            try:
                data = self._body()
                if self.path == "/api/connect":
                    ado = make_ado(load_config(), data.get("pat"), (data.get("project_url") or "").strip() or None)
                    State.repos = ado.list_repos()
                    State.ado = ado
                    State.project_url = ado.project_url
                    State.jobs.clear()  # đổi project thì kết quả cũ không còn đúng
                    self._json({"repos": State.repos})
                elif self.path == "/api/scan":
                    self._start_scan(data)
                elif self.path == "/api/pickfolder":
                    self._json({"path": pick_folder(data.get("initial") or "")})
                elif self.path == "/api/dryrun":
                    self._start_dryrun(data)
                else:
                    self._json({"error": "not found"}, 404)
            except (AdoError, KeyError, ValueError) as e:
                self._json({"error": str(e)}, 400)

        def _start_dryrun(self, data):
            root = (data.get("root") or "").strip()
            repos = list(data.get("repos") or [])
            branches = [b.strip() for b in data.get("branches") or [] if b.strip()]
            if not root or not os.path.isdir(root):
                return self._json({"error": "Thư mục chứa các bản clone không tồn tại: " + root}, 400)
            if not repos or len(branches) < 2:
                return self._json({"error": "chọn ít nhất 1 repo và 2 branch"}, 400)
            if State.dry and State.dry["status"] == "running":
                return self._json({"error": "đang có lần merge thử khác chạy"}, 409)
            job = {"status": "running", "done": 0, "total": len(repos), "current": "", "results": None,
                   "branches": branches}
            State.dry = job

            def run():
                try:
                    out = []
                    for n in repos:
                        job["current"] = n
                        out.append(merge_dryrun.run_repo(n, os.path.join(root, n), branches,
                                                         (data.get("start") or "").strip() or None,
                                                         bool(data.get("fetch", True)), lambda m: None))
                        job["done"] = len(out)
                    job["results"] = out
                    job["status"] = "done"
                except Exception as e:  # noqa: BLE001 - báo lỗi lên UI
                    job.update(status="error", error=str(e))

            threading.Thread(target=run, daemon=True).start()
            self._json({"ok": True})

        def _start_scan(self, data):
            if not State.ado:
                return self._json({"error": "chưa kết nối"}, 400)
            by_name = {r["name"]: r for r in State.repos}
            repos = [by_name[n] for n in data["repos"] if n in by_name]
            branches = [b.strip() for b in data["branches"] if b.strip()]
            base = (data.get("base") or "").strip() or None
            if not repos or not branches:
                return self._json({"error": "chọn ít nhất 1 repo và 2 branch"}, 400)
            # lưu cấu hình (không có PAT) để chạy lại bằng CLI
            with open(CONFIG, "w", encoding="utf-8") as f:
                json.dump({"project_url": State.ado.project_url, "repos": [r["name"] for r in repos],
                           "branches": branches, "base": base},
                          f, ensure_ascii=False, indent=2)
            if any(j["status"] == "running" for j in State.jobs.values()):
                return self._json({"error": "đang có lần quét khác chạy, đợi xong rồi quét lại"}, 409)
            State.jobs.clear()  # mỗi lần quét làm lại từ đầu, bỏ kết quả cũ
            jid = uuid.uuid4().hex[:8]
            job = {"id": jid, "status": "running", "done": 0, "total": len(repos), "current": "",
                   "results": None, "branches": branches, "base": base}
            State.jobs[jid] = job

            def prog(d, t, n):
                job.update(done=d, current=n)

            def run():
                try:
                    job["results"] = scan(State.ado, repos, branches, base, progress=prog)
                    job["status"] = "done"
                except Exception as e:  # noqa: BLE001 - báo lỗi lên UI
                    job.update(status="error", error=str(e))

            threading.Thread(target=run, daemon=True).start()
            self._json({"id": jid})

    return H


def cmd_serve(args):
    srv = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler())
    print(f"UI: http://localhost:{args.port}  (Ctrl+C để dừng)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    p =argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("serve")
    s.add_argument("--port", type=int, default=8765)
    s.set_defaults(fn=cmd_serve)
    r = sub.add_parser("run")
    r.add_argument("--config")
    r.add_argument("--group-by", choices=["ticket", "commit"], help="đếm theo ticket (mặc định) hoặc commit")
    r.set_defaults(fn=cmd_run)
    sub.add_parser("repos").set_defaults(fn=cmd_repos)
    args = p.parse_args()
    try:
        args.fn(args)
    except AdoError as e:
        sys.exit(f"Lỗi: {e}")


if __name__ == "__main__":
    main()
