import os

from flask import Flask
from flask_socketio import SocketIO

from controllers import chat, routes
from models.database import db


BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__, template_folder="views")
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "chave_secreta_rede_social")
app.config["PERMANENT_SESSION_LIFETIME"] = 3600
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(
    BASE_DIR, "models", "rede_social.sqlite3"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join(BASE_DIR, "static", "uploads")
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

db.init_app(app)
routes.init_app(app)
chat.init_app(socketio)


if __name__ == "__main__":
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    os.makedirs(os.path.join(BASE_DIR, "models"), exist_ok=True)
    with app.app_context():
        db.create_all()
    socketio.run(app, host="0.0.0.0", port=5000, debug=True)