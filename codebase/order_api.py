"""API cho không gian đơn hàng demo. Chạy bằng python -m codebase.order_api."""

import argparse
import json
import secrets
import sys
import threading
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlsplit

from .order_data import OrderData
from .order_workflow import OrderError, OrderSession, OrderWorkspace


COOKIE = "parcelly_demo"
DEMO_SEED = Path(__file__).resolve().parents[1] / "data" / "database_ps_lazada.json"
POST_ROUTES = {
    "/api/diagnose_order": ("diagnose_order", ("order_id",)),
    "/api/initiate_handoff": ("initiate_handoff", ("order_id", "target_type")),
    "/api/return_to_ai": ("return_to_ai", ("order_id",)),
    "/api/chat": ("chat", ("text",)),
    "/api/generate_hub_pickup": ("generate_hub_pickup", ("order_id", "hub_id")),
    "/api/execute_instant_cancel": ("execute_instant_cancel", ("order_id", "confirmed", "reason_code", "alternative_shop_id")),
    "/api/draft_reorder": ("draft_reorder", ("order_id", "shop_id")),
    "/api/tag_replacement": ("tag_replacement", ("order_id", "shop_id")),
    "/api/reset_demo_order": ("reset_demo_order", ("order_id",)),
}


class OrderServer(ThreadingHTTPServer):
    def __init__(self, port: int, workspace: OrderWorkspace):
        super().__init__(("127.0.0.1", port), OrderHandler)
        self.workspace = workspace
        self.sessions: dict[str, tuple[OrderSession, threading.Lock]] = {}
        self.sessions_lock = threading.Lock()

    def get_session(self, token: str) -> tuple[OrderSession, threading.Lock, str | None]:
        with self.sessions_lock:
            if token in self.sessions:
                session, lock = self.sessions[token]
                return session, lock, None
            token = secrets.token_urlsafe(24)
            session, lock = OrderSession(self.workspace), threading.Lock()
            self.sessions[token] = (session, lock)
            return session, lock, token


class OrderHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.handle_api()

    def do_POST(self):
        self.handle_api()

    def handle_api(self):
        token = None
        try:
            if urlsplit(f"//{self.headers.get('Host', '')}").hostname not in {"localhost", "127.0.0.1"}:
                raise OrderError(403, "API demo chỉ phục vụ trên máy này.")
            path = urlsplit(self.path).path
            if self.command == "GET" and path == "/api/orders":
                method, args = "list_orders", []
            elif self.command == "POST" and path in POST_ROUTES:
                method, fields = POST_ROUTES[path]
                body = self.read_json()
                args = [body.get(field) for field in fields]
            else:
                raise OrderError(404, "Không tìm thấy thao tác này.")
            cookies = SimpleCookie(self.headers.get("Cookie", ""))
            cookie = cookies.get(COOKIE)
            session, lock, token = self.server.get_session(cookie.value if cookie else "")
            with lock:
                result = getattr(session, method)(*args)
            self.reply(200, result, token)
        except OrderError as error:
            self.reply(error.status, {"error": str(error)}, token)
        except (URLError, TimeoutError, NotImplementedError) as error:
            print(f"Lỗi kết nối model: {error}", file=sys.stderr)
            self.reply(503, {"error": "Chưa kết nối được mô hình. Hãy kiểm tra cấu hình nhà cung cấp rồi gửi lại tin nhắn."}, token)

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
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if token:
            self.send_header("Set-Cookie", f"{COOKIE}={token}; Path=/api; HttpOnly; SameSite=Strict")
        self.end_headers()
        self.wfile.write(body)


def main():
    parser = argparse.ArgumentParser(description="API trợ lý đơn hàng mô phỏng")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with OrderServer(args.port, OrderWorkspace(OrderData(DEMO_SEED))) as server:
        print(f"Order API: http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
