from flask import Flask, render_template, request, flash, redirect, url_for
from database import db, User
from werkzeug.security import generate_password_hash, check_password_hash
import os
from dotenv import load_dotenv
from flask_login import login_user, LoginManager, logout_user, login_required
from flask_wtf import FlaskForm, CSRFProtect
from wtforms import StringField, PasswordField,  SubmitField
from wtforms.validators import DataRequired, InputRequired, Length, EqualTo

load_dotenv()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///noteapp.db"
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")
csrf = CSRFProtect(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

db.init_app(app)


class RegisterForm(FlaskForm):
    username = StringField('username', validators=[
        InputRequired(message="Preencha todos os campos."),
        Length(min=8, message="O username deve ter no mínimo 8 caracteres.")])
    password = PasswordField('password', validators=[
        InputRequired(message="Preencha todos os campos."),
        Length(min=8, message="A senha deve ter no mínimo 8 caracteres.")])
    send = SubmitField('send')
    confirm_password = PasswordField('confirm_password', validators=[
        InputRequired(message="Preencha todos os campos."),
        EqualTo('password', message="As senhas não coincidem.")
        
    ])


class LoginForm(FlaskForm):
    username = StringField('username', validators=[
        InputRequired(message="Preencha todos os campos.")
    ])
    password = PasswordField('password', validators=[
        InputRequired(message="Preencha todos os campos.")
    ])
    send = SubmitField('send')

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.route("/")
@login_required
def home():
    return render_template("home.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()

    if form.validate_on_submit():

        username = form.username.data.strip()
        password = form.password.data.strip()

        if not User.query.filter_by(username=username).first():
            password_hash = generate_password_hash(password)
            user = User(username=username, password_hash=password_hash)
            db.session.add(user)
            db.session.commit()
            flash("Cadastro realizado com sucesso.", "success")
        else:
            flash("Usuário já existe.", "danger")

    return render_template("register.html", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():

        username = form.username.data.strip()
        password = form.password.data.strip()


        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash("Usuário logado com sucesso.", "success")
            return redirect(url_for("home"))
        else:
            flash("Username e/ou senha incorreta.", "danger")

    return render_template("login.html", form=form)


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Você saiu com sucesso.", "success")
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
