from flask import Blueprint, request, jsonify
from flask_login import login_user as flask_login_user, logout_user, login_required, current_user
from app.services import auth_service

auth_api_bp = Blueprint("auth_api", __name__)


@auth_api_bp.route("/register", methods=["POST"])
def api_register():
    data = request.get_json()
    required_fields = ["email", "password", "first_name", "last_name"]
    for field in required_fields:
        if not data.get(field):
            return jsonify({"error": f"Поле {field} обязательно"}), 400
    user, message = auth_service.register_user(
        email=data["email"],
        password=data["password"],
        first_name=data["first_name"],
        last_name=data["last_name"],
        patronymic=data.get("patronymic"),
        phone_number=data.get("phone_number"),
    )
    if user is None:
        return jsonify({"error": message}), 400
    return jsonify({"message": "success", "email": user.email}), 201


@auth_api_bp.route("/verify", methods=["POST"])
def api_verify():
    data = request.get_json()
    email = data.get("email")
    code = data.get("code")
    if not email or not code:
        return jsonify({"error": "Email и код обязательны"}), 400
    success, message = auth_service.verify_registration_code(email, code)
    if not success:
        return jsonify({"error": message}), 400
    return jsonify({"message": message}), 200


@auth_api_bp.route("/resend", methods=["POST"])
def api_resend():
    data = request.get_json()
    email = data.get("email")
    if not email:
        return jsonify({"error": "Email обязателен"}), 400
    success, message = auth_service.resend_verification_code(email)
    if not success:
        return jsonify({"error": message}), 400
    return jsonify({"message": message}), 200


@auth_api_bp.route("/login", methods=["POST"])
def api_login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")
    remember = data.get("remember", False)
    if not email or not password:
        return jsonify({"error": "Email и пароль обязательны"}), 400
    user, message = auth_service.login_user(email, password)
    if message == "2fa_required":
        return jsonify({"message": "2fa_required", "email": email}), 202
    if user is None:
        return jsonify({"error": message}), 401
    flask_login_user(user, remember=remember)
    return jsonify({
        "message": "success",
        "user": {
            "id": str(user.id),
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role.value,
        },
    }), 200


@auth_api_bp.route("/verify-2fa", methods=["POST"])
def api_verify_2fa():
    data = request.get_json()
    email = data.get("email")
    code = data.get("code")
    remember = data.get("remember", False)
    if not email or not code:
        return jsonify({"error": "Email и код обязательны"}), 400
    user, message = auth_service.verify_2fa_code(email, code)
    if user is None:
        return jsonify({"error": message}), 401
    flask_login_user(user, remember=remember)
    return jsonify({
        "message": "success",
        "user": {
            "id": str(user.id),
            "email": user.email,
            "first_name": user.first_name,
            "last_name": user.last_name,
            "role": user.role.value,
        },
    }), 200


@auth_api_bp.route("/logout", methods=["POST"])
@login_required
def api_logout():
    logout_user()
    return jsonify({"message": "success"}), 200


@auth_api_bp.route("/reset-request", methods=["POST"])
def api_reset_request():
    data = request.get_json()
    email = data.get("email")
    if not email:
        return jsonify({"error": "Email обязателен"}), 400
    success, message = auth_service.request_password_reset(email)
    if not success:
        return jsonify({"error": message}), 400
    return jsonify({"message": message}), 200


@auth_api_bp.route("/reset-verify", methods=["POST"])
def api_reset_verify():
    data = request.get_json()
    email = data.get("email")
    code = data.get("code")
    if not email or not code:
        return jsonify({"error": "Email и код обязательны"}), 400
    success, message = auth_service.verify_reset_code(email, code)
    if not success:
        return jsonify({"error": message}), 400
    return jsonify({"message": message}), 200


@auth_api_bp.route("/reset-password", methods=["POST"])
def api_reset_password():
    data = request.get_json()
    email = data.get("email")
    code = data.get("code")
    new_password = data.get("new_password")
    if not email or not code or not new_password:
        return jsonify({"error": "Email, код и новый пароль обязательны"}), 400
    success, message = auth_service.reset_password(email, code, new_password)
    if not success:
        return jsonify({"error": message}), 400
    return jsonify({"message": message}), 200


@auth_api_bp.route("/me", methods=["GET"])
@login_required
def api_me():
    return jsonify({
        "user": {
            "id": str(current_user.id),
            "email": current_user.email,
            "first_name": current_user.first_name,
            "last_name": current_user.last_name,
            "patronymic": current_user.patronymic,
            "phone_number": current_user.phone_number,
            "role": current_user.role.value,
            "is_active": current_user.is_active,
        }
    }), 200
