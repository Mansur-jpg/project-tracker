"""Регистрация, вход и выход."""
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.forms.auth_forms import RegistrationForm, LoginForm
from app.models import User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = RegistrationForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        username = form.username.data.strip()
        if User.query.filter((User.email == email) | (User.username == username)).first():
            flash("Email или имя уже заняты.", "warning")
        else:
            user = User(username=username, email=email)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            return redirect(url_for("main.dashboard"))
    return render_template("auth/register.html", form=form)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip().lower()).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for("main.dashboard"))
        flash("Неверный email или пароль.", "danger")
    return render_template("auth/login.html", form=form)


@auth_bp.post("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))

@auth_bp.route("/account", methods=["GET", "POST"])
@login_required
def account():
    from app.forms.account_forms import AccountForm
    form = AccountForm(obj=current_user)
    if form.validate_on_submit():
        username = form.username.data.strip()
        other = User.query.filter(User.username == username, User.id != current_user.id).first()
        if other:
            flash("Это имя уже занято.", "warning")
        else:
            current_user.username = username
            current_user.work_hours_per_day = form.work_hours_per_day.data
            db.session.commit()
            flash("Настройки аккаунта сохранены.", "success")
            return redirect(url_for("auth.account"))
    return render_template("auth/account.html", form=form)
