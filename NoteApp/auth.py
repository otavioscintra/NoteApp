from flask import Blueprint, render_template, flash, redirect, url_for
from database import db, User
from extensions import login_manager
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField,  SubmitField
from wtforms.validators import InputRequired, Length, EqualTo

auth = Blueprint('auth', __name__)


class RegisterForm(FlaskForm):
    username = StringField('username', validators=[
        InputRequired(message="Preencha todos os campos."),
        Length(min=8, message="O username deve ter no mínimo 8 caracteres.")])
    password = PasswordField('password', validators=[
        InputRequired(message="Preencha todos os campos."),
        Length(min=8, message="A senha deve ter no mínimo 8 caracteres.")])
    confirm_password = PasswordField('confirm_password', validators=[
        InputRequired(message="Preencha todos os campos."),
        EqualTo('password', message="As senhas não coincidem.")
    ])
    send = SubmitField('send')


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


@auth.route("/")
@login_required
def home():
    return render_template("home.html")


@auth.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()

    if form.validate_on_submit():

        username = form.username.data.strip()
        password = form.password.data

        if not User.query.filter_by(username=username).first():
            password_hash = generate_password_hash(password)
            user = User(username=username, password_hash=password_hash)
            db.session.add(user)
            db.session.commit()
            flash("Cadastro realizado com sucesso.", "success")
            return redirect(url_for("auth.login"))
        else:
            flash("Usuário já existe.", "danger")

    return render_template("register.html", form=form, title="Registro")


@auth.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():

        username = form.username.data.strip()
        password = form.password.data

        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for("auth.home"))
        else:
            flash("Username e/ou senha incorreta.", "danger")

    return render_template("login.html", form=form, title="Login")


@auth.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("Você saiu com sucesso.", "success")
    return redirect(url_for("auth.login"))
