"""API cho không gian đơn hàng demo. Chạy bằng python -m codebase.order_api."""

import argparse
import json
import secrets
import sys
import threading
import time
import uuid
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import URLError
from urllib.parse import urlsplit

from .order_data import LAZADA_SEED_PATH, SEED_PATH, OrderData
from .ai import ModelError
from .decision_log import record_final
from .order_workflow import OrderError, OrderSession, OrderWorkspace
from .rule_engine import POLICY_VERSION


COOKIE = "parcelly_demo"
POST_ROUTES = {
    "/api/diagnose_order": ("diagnose_order", ("order_id",)),
    "/api/initiate_handoff": ("initiate_handoff", ("order_id", "target_type")),
    "/api/return_to_ai": ("return_to_ai", ("order_id",)),
    "/api/chat": ("chat", ("text",)),
    "/api/generate_hub_pickup": ("generate_hub_pickup", ("order_id", "hub_id", "assessment_id")),
    "/api/execute_instant_cancel": ("execute_instant_cancel", ("order_id", "confirmed", "reason_code", "alternative_shop_id", "assessment_id")),
    "/api/draft_reorder": ("draft_reorder", ("order_id", "shop_id", "assessment_id")),
    "/api/tag_replacement": ("tag_replacement", ("order_id", "shop_id", "assessment_id")),
    "/api/reset_demo_order": ("reset_demo_order", ("order_id", "assessment_id")),
}


class OrderServer(ThreadingHTTPServer):
    def __init__(self, port: int, workspace: OrderWorkspace):
        super().__init__(("127.0.0.1", port), OrderHandler)
        self.workspace = workspace
        self.sessions: dict[str, tuple[OrderSession, threading.Lock]] = {}
        self.sessions_lock = threading.Lock()
        self.session_access = {}

    def get_session(self, token: str) -> tuple[OrderSession, threading.Lock, str | None]:
        with self.sessions_lock:
            now = time.monotonic()
            for expired in [key for key, accessed in self.session_access.items() if now - accessed > 3600]:
                self.sessions.pop(expired, None)
                self.session_access.pop(expired, None)
            if token in self.sessions:
                session, lock = self.sessions[token]
                self.session_access[token] = now
                return session, lock, None
            if len(self.sessions) >= 128:
                raise OrderError(503, "Phiên demo đang đầy. Vui lòng thử lại sau.")
            token = secrets.token_urlsafe(24)
            session, lock = OrderSession(self.workspace), threading.Lock()
            self.sessions[token] = (session, lock)
            self.session_access[token] = now
            return session, lock, token


class OrderHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.handle_api()

    def do_POST(self):
        self.handle_api()

    def handle_api(self):
        token = None
        self.started_at = time.perf_counter()
        self.trace_id = uuid.uuid4().hex
        self.session_lock_wait_ms = None
        try:
            if urlsplit(f"//{self.headers.get('Host', '')}").hostname not in {"localhost", "127.0.0.1"}:
                raise OrderError(403, "API demo chỉ phục vụ trên máy này.")
            path = urlsplit(self.path).path
            origin = self.headers.get("Origin")
            if origin and urlsplit(origin).hostname not in {"localhost", "127.0.0.1"}:
                raise OrderError(403, "Nguồn yêu cầu không thuộc phiên local.")
            if self.command == "GET" and path == "/api/health":
                self.reply(200, {"status": "ok", "synthetic": True, "external_effect": False,
                                 "policy_version": POLICY_VERSION}, None)
                return
            if self.command == "GET" and path == "/api/orders":
                method, args = "list_orders", []
            elif self.command == "POST" and path in POST_ROUTES:
                method, fields = POST_ROUTES[path]
                body = self.read_json()
                if set(body) - set(fields):
                    raise OrderError(400, "Yêu cầu chứa trường không được hỗ trợ.")
                args = [body.get(field) for field in fields]
            else:
                raise OrderError(404, "Không tìm thấy thao tác này.")
            cookies = SimpleCookie(self.headers.get("Cookie", ""))
            cookie = cookies.get(COOKIE)
            session, lock, token = self.server.get_session(cookie.value if cookie else "")
            waiting_at = time.perf_counter()
            with lock:
                self.session_lock_wait_ms = round((time.perf_counter() - waiting_at) * 1000, 2)
                result = getattr(session, method)(*args)
            self.reply(200, result, token)
        except OrderError as error:
            self.reply(error.status, {"error": str(error)}, token)
        except (URLError, TimeoutError, NotImplementedError, ModelError):
            self.reply(503, {"error": "Chưa kết nối được mô hình. Hãy kiểm tra cấu hình nhà cung cấp rồi gửi lại tin nhắn."}, token)
        except (ValueError, KeyError, TypeError, OSError):
            self.reply(503, {"error": "Dữ liệu hoặc công cụ chưa sẵn sàng. Chưa thực hiện thay đổi nào."}, token)

    def read_json(self) -> dict:
        if self.headers.get_content_type() != "application/json":
            raise OrderError(415, "API nhận nội dung JSON.")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 16384:
                raise OrderError(413, "Yêu cầu quá dài hoặc trống.")
            data = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeError):
            raise OrderError(400, "Nội dung JSON không hợp lệ.") from None
        if not isinstance(data, dict):
            raise OrderError(400, "Yêu cầu phải là một đối tượng JSON.")
        for field, value in data.items():
            if field != "confirmed" and value is not None and not isinstance(value, str):
                raise OrderError(400, "Giá trị trong yêu cầu không hợp lệ.")
        return data

    def reply(self, status: int, data: dict, token: str | None):
        trace = record_final(urlsplit(self.path).path, status, data, (time.perf_counter() - self.started_at) * 1000,
                             self.trace_id, self.session_lock_wait_ms)
        data = {**data, **trace}
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        if token:
            self.send_header("Set-Cookie", f"{COOKIE}={token}; Path=/api; HttpOnly; SameSite=Strict")
        self.end_headers()
        self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser(description="API trợ lý đơn hàng mô phỏng")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--dataset", choices=("lazada", "ord"), default="lazada",
                        help="Dùng ord để chạy lại bản demo và benchmark ORD gốc.")
    args = parser.parse_args()
    seed = LAZADA_SEED_PATH if args.dataset == "lazada" else SEED_PATH
    with OrderServer(args.port, OrderWorkspace(OrderData(seed))) as server:
        print(f"Order API: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
