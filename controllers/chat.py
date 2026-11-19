from flask import session
from flask_socketio import emit


def init_app(socketio):
    @socketio.on("connect")
    def handle_connect():
        if "usuario_id" not in session:
            return False

    @socketio.on("join")
    def handle_join():
        nickname = session.get("usuario_nome")
        if not nickname:
            return False
        emit("join", {"nickname": nickname}, broadcast=True)

    @socketio.on("msg")
    def handle_message(data):
        nickname = session.get("usuario_nome")
        if not nickname or not isinstance(data, dict):
            return
        message = str(data.get("msg", "")).strip()[:1000]
        if message:
            emit(
                "showmsg",
                {"nickname": nickname, "msg": message},
                broadcast=True,
            )