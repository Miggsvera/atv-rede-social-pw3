import os
import uuid

from flask import (
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

from models.database import Post, Usuario, db


ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}


def init_app(app):
    @app.before_request
    def check_auth():
        public_endpoints = {"home", "login", "cadastro", "static"}
        protected_endpoints = {"feed", "upload", "chat", "logout"}
        if request.endpoint in public_endpoints or request.endpoint is None:
            return None
        if request.endpoint in protected_endpoints and "usuario_id" not in session:
            return redirect(url_for("login"))
        return None

    @app.route("/")
    def home():
        if "usuario_id" in session:
            return redirect(url_for("feed"))
        return redirect(url_for("login"))

    @app.route("/cadastro", methods=["GET", "POST"])
    def cadastro():
        if request.method == "POST":
            nome = request.form.get("nome", "").strip()
            email = request.form.get("email", "").strip().lower()
            senha = request.form.get("senha", "")

            if not nome or not email or not senha:
                flash("Preencha todos os campos.", "error")
                return render_template("cadastro.html")
            if Usuario.query.filter_by(email=email).first():
                flash("Este e-mail já está cadastrado.", "error")
                return render_template("cadastro.html")

            usuario = Usuario(
                nome=nome,
                email=email,
                senha=generate_password_hash(senha, method="scrypt"),
            )
            db.session.add(usuario)
            db.session.commit()
            flash("Cadastro realizado. Entre com sua conta.", "success")
            return redirect(url_for("login"))

        return render_template("cadastro.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            senha = request.form.get("senha", "")
            usuario = Usuario.query.filter_by(email=email).first()

            if usuario and check_password_hash(usuario.senha, senha):
                session.clear()
                session["usuario_id"] = usuario.id
                session["usuario_nome"] = usuario.nome
                session["usuario_email"] = usuario.email
                session.permanent = True
                flash("Bem-vindo ao seu feed.", "success")
                return redirect(url_for("feed"))

            flash("E-mail ou senha incorretos.", "error")

        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        flash("Você saiu da sua conta.", "success")
        return redirect(url_for("login"))

    @app.route("/feed")
    def feed():
        posts = Post.query.order_by(Post.data_post.desc(), Post.id.desc()).all()
        return render_template("feed.html", posts=posts)

    @app.route("/upload", methods=["POST"])
    def upload():
        arquivo = request.files.get("file")
        legenda = request.form.get("legenda", "").strip()[:255]

        if not arquivo or not arquivo.filename:
            flash("Selecione uma imagem para publicar.", "error")
            return redirect(url_for("feed"))

        nome_seguro = secure_filename(arquivo.filename)
        extensao = nome_seguro.rsplit(".", 1)[-1].lower() if "." in nome_seguro else ""
        if extensao not in ALLOWED_EXTENSIONS:
            flash("Formato inválido. Use PNG, JPG, JPEG ou GIF.", "error")
            return redirect(url_for("feed"))

        nome_arquivo = f"{uuid.uuid4().hex}.{extensao}"
        caminho = os.path.join(app.config["UPLOAD_FOLDER"], nome_arquivo)
        arquivo.save(caminho)

        post = Post(
            imagem=nome_arquivo,
            legenda=legenda,
            usuario_id=session["usuario_id"],
        )
        db.session.add(post)
        db.session.commit()
        flash("Sua foto foi publicada.", "success")
        return redirect(url_for("feed"))

    @app.route("/chat")
    def chat():
        return render_template("chat.html", nickname=session["usuario_nome"])