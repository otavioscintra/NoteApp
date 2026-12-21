from flask import Flask, render_template, request, flash, redirect, url_for
from database import db, User
from werkzeug.security import generate_password_hash, check_password_hash
import os
from dotenv import load_dotenv
from flask_login import login_user, LoginManager, logout_user, login_required

load_dotenv()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///noteapp.db"
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

db.init_app(app)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.route("/")
@login_required
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")

        if not password or not username:
            flash("Preencha todos os campos.")
        else:
            if not User.query.filter_by(username=username).first():
                password_hash = generate_password_hash(password)
                user = User(username=username, password_hash=password_hash)
                db.session.add(user)
                db.session.commit()
                flash("Cadastro realizado com sucesso.")
            else:
                flash("Usuário já existe.")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if not password or not username:
            flash("Preencha todos os campos.")
        else:
            user = User.query.filter_by(username=username).first()
            if user and check_password_hash(user.password_hash, password):
                login_user(user)
                flash("Usuário logado com sucesso.")
                return redirect(url_for("home"))
            else:
                flash("Username e/ou senha incorreta.")

    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Você saiu com sucesso.")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
