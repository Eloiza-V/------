import requests
from flask import Blueprint, render_template, request, session, redirect, url_for, current_app

auth_bp = Blueprint("auth", __name__)


def _identity_url(path: str) -> str:
    return current_app.config["IDENTITY_SERVICE_URL"] + path


def _logged_in() -> bool:
    return "user" in session


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if _logged_in():
        return redirect(url_for("main.index"))

    error = None
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        remember = bool(request.form.get("remember"))

        try:
            resp = requests.post(
                _identity_url("/api/auth/login"),
                json={"email": email, "password": password, "remember": remember},
                timeout=5,
            )
            data = resp.json()

            if resp.status_code == 202 and data.get("message") == "2fa_required":
                session["pending_2fa_email"] = email
                session["pending_2fa_remember"] = remember
                return redirect(url_for("auth.verify_2fa"))

            if resp.status_code == 200:
                session["user"] = data["user"]
                identity_sid = resp.cookies.get("identity_sid", "")
                session["identity_session"] = identity_sid
                response = redirect(url_for("main.index"))
                if identity_sid:
                    response.set_cookie("identity_sid", identity_sid,
                                        httponly=True, samesite="Lax")
                return response

            error = data.get("error", "Ошибка входа")
        except requests.RequestException:
            error = "Сервис авторизации недоступен"

    return render_template("auth/login.html", error=error)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if _logged_in():
        return redirect(url_for("main.index"))

    error = None
    success = None
    if request.method == "POST":
        payload = {
            "email": request.form.get("email", "").strip(),
            "password": request.form.get("password", ""),
            "first_name": request.form.get("first_name", "").strip(),
            "last_name": request.form.get("last_name", "").strip(),
            "patronymic": request.form.get("patronymic", "").strip() or None,
            "phone_number": request.form.get("phone_number", "").strip() or None,
        }
        try:
            resp = requests.post(_identity_url("/api/auth/register"), json=payload, timeout=5)
            data = resp.json()
            if resp.status_code == 201:
                email = payload["email"]
                return redirect(url_for("auth.verify", email=email, registered=1))
            else:
                error = data.get("error", "Ошибка регистрации")
        except requests.RequestException:
            error = "Сервис авторизации недоступен"

    return render_template("auth/register.html", error=error, success=success)


@auth_bp.route("/verify", methods=["GET", "POST"])
def verify():
    error = None
    success = None
    email = request.args.get("email") or request.form.get("email", "")
    if request.method == "POST":
        code = request.form.get("code", "")
        try:
            resp = requests.post(_identity_url("/api/auth/verify"), json={"email": email, "code": code}, timeout=5)
            data = resp.json()
            if resp.status_code == 200:
                return redirect(url_for("auth.login", verified=1))
            error = data.get("error", "Неверный код")
        except requests.RequestException:
            error = "Сервис недоступен"
    return render_template("auth/verify.html", error=error, success=success, email=email)


@auth_bp.route("/resend", methods=["POST"])
def resend():
    email = request.form.get("email", "")
    try:
        resp = requests.post(_identity_url("/api/auth/resend"), json={"email": email}, timeout=5)
        data = resp.json()
        if resp.status_code == 200:
            return redirect(url_for("auth.verify", email=email, resent=1))
        error = data.get("error", "Не удалось отправить код")
    except requests.RequestException:
        error = "Сервис недоступен"
    return redirect(url_for("auth.verify", email=email, resend_error=error))


@auth_bp.route("/2fa", methods=["GET", "POST"])
def verify_2fa():
    if _logged_in():
        return redirect(url_for("main.index"))
    email = session.get("pending_2fa_email")
    if not email:
        return redirect(url_for("auth.login"))

    error = None
    if request.method == "POST":
        code = request.form.get("code", "")
        remember = session.get("pending_2fa_remember", False)
        try:
            resp = requests.post(
                _identity_url("/api/auth/verify-2fa"),
                json={"email": email, "code": code, "remember": remember},
                timeout=5,
            )
            data = resp.json()
            if resp.status_code == 200:
                session.pop("pending_2fa_email", None)
                session.pop("pending_2fa_remember", None)
                session["user"] = data["user"]
                identity_sid = resp.cookies.get("identity_sid", "")
                session["identity_session"] = identity_sid
                response = redirect(url_for("main.index"))
                if identity_sid:
                    response.set_cookie("identity_sid", identity_sid,
                                        httponly=True, samesite="Lax")
                return response
            error = data.get("error", "Неверный код")
        except requests.RequestException:
            error = "Сервис недоступен"
    return render_template("auth/2fa.html", error=error, email=email)


@auth_bp.route("/forgot", methods=["GET", "POST"])
def forgot():
    if _logged_in():
        return redirect(url_for("main.index"))
    error = None
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        try:
            requests.post(_identity_url("/api/auth/reset-request"), json={"email": email}, timeout=5)
        except requests.RequestException:
            pass
        # Всегда редиректим — не раскрываем, есть ли такой email
        return redirect(url_for("auth.reset_verify", email=email))
    return render_template("auth/forgot.html", error=error)


@auth_bp.route("/reset-verify", methods=["GET", "POST"])
def reset_verify():
    email = request.args.get("email") or request.form.get("email", "")
    error = None
    if request.method == "POST":
        code = request.form.get("code", "")
        try:
            resp = requests.post(
                _identity_url("/api/auth/reset-verify"),
                json={"email": email, "code": code},
                timeout=5,
            )
            data = resp.json()
            if resp.status_code == 200:
                return redirect(url_for("auth.reset_password", email=email, code=code))
            error = data.get("error", "Неверный код")
        except requests.RequestException:
            error = "Сервис недоступен"
    return render_template("auth/reset_verify.html", error=error, email=email)


@auth_bp.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    email = request.args.get("email") or request.form.get("email", "")
    code = request.args.get("code") or request.form.get("code", "")
    error = None
    if request.method == "POST":
        new_password = request.form.get("password", "")
        try:
            resp = requests.post(
                _identity_url("/api/auth/reset-password"),
                json={"email": email, "code": code, "new_password": new_password},
                timeout=5,
            )
            data = resp.json()
            if resp.status_code == 200:
                return redirect(url_for("auth.login", reset=1))
            error = data.get("error", "Ошибка при смене пароля")
        except requests.RequestException:
            error = "Сервис недоступен"
    return render_template("auth/reset_password.html", error=error, email=email, code=code)


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    response = redirect(url_for("main.index"))
    response.delete_cookie("identity_sid")
    return response
