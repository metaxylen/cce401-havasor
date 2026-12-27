"""Checks of the screen without a browser. Run: uv run python test_app.py"""

import json
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from streamlit.testing.v1 import AppTest

import backend

HERE = Path(__file__).parent
FIRST = list(backend.EXAMPLES)[0]
os.environ.pop("HAVASOR_API_URL", None)


def chat(*questions):
    app = AppTest.from_file(str(HERE / "chat_page.py"), default_timeout=30).run()
    for question in questions:
        app.chat_input[0].set_value(question).run()
    assert not app.exception, app.exception
    return app


def charts_in(app):
    return len(app.get("vega_lite_chart")) + len(app.get("arrow_vega_lite_chart"))


def test_every_example():
    for question, answer in backend.EXAMPLES.items():
        app = chat(question)
        assert answer["answer"] in [text.value for text in app.markdown], question
        assert charts_in(app) == (answer["chart"] != "none"), question


def test_button_and_history():
    app = chat()
    assert charts_in(app) == 1  # the strip of twelve months, shown only before the first question
    app.button[0].click().run()
    app.chat_input[0].set_value("PM2.5 nedir?").run()
    assert not app.exception
    assert [message["role"] for message in app.session_state.messages] == ["user", "assistant"] * 2
    assert len(app.chat_message) == 4 and charts_in(app) == 1


def test_capitals_do_not_matter():
    assert backend.ask("  istanbul mu daha kirli izmir mi") == backend.EXAMPLES[FIRST]


def test_unknown_question_is_refused():
    app = chat("Bana bir şiir yaz")
    assert "örnek soruları" in app.error[0].value and charts_in(app) == 0


def test_map():
    app = AppTest.from_file(str(HERE / "map_page.py"), default_timeout=30).run()
    assert not app.exception, app.exception
    assert charts_in(app) == 2 and "22,1" in app.metric[0].value
    app.segmented_control[0].set_value("2025-12").run()
    assert not app.exception and "42,7" in app.metric[0].value


class FakeApi(BaseHTTPRequestHandler):
    """Stands in for the FastAPI backend: sends back whatever `reply` holds."""
    reply, asked = b"", []

    def do_POST(self):
        FakeApi.asked.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(self.reply)

    def log_message(self, *args):
        pass


def test_api():
    server = HTTPServer(("localhost", 0), FakeApi)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    os.environ["HAVASOR_API_URL"] = f"http://localhost:{server.server_port}"
    try:
        FakeApi.reply = json.dumps(backend.EXAMPLES[FIRST]).encode()
        assert charts_in(chat("Herhangi bir soru")) == 1
        assert FakeApi.asked[-1] == ("/ask", {"question": "Herhangi bir soru"})
        FakeApi.reply = b'{"answer": "Yalnizca metin"}'  # the smallest answer that still works
        assert "Yalnizca metin" in [text.value for text in chat("Soru").markdown]
        for bad in (b"not json", b"[]", b"{}", b'{"answer": "x", "data": [{"city": "Ankara"}]}'):
            FakeApi.reply = bad
            assert "beklenmeyen" in chat("Soru").error[0].value, bad
        server.shutdown()
        server.server_close()
        assert "ulaşılamıyor" in chat("Soru").error[0].value
    finally:
        del os.environ["HAVASOR_API_URL"]


def test_slow_api():
    server = HTTPServer(("localhost", 0), FakeApi)  # accepts the connection but never answers
    limit, backend.TIMEOUT = backend.TIMEOUT, 0.3
    try:
        assert "uzun sürdü" in backend.ask_api(f"http://localhost:{server.server_port}", "Soru")["answer"]
    finally:
        backend.TIMEOUT = limit
        server.server_close()


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
            print("ok ", name)
