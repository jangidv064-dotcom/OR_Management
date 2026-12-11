from datetime import datetime

from flask import (
    Blueprint,
    request,
    jsonify,
    session
)

import re


def validate_password(password):
    if len(password) < 8:
        return False, "Password must be at least 8 characters long."

    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."

    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."

    if not re.search(r"[0-9]", password):
        return False, "Password must contain at least one number."

    if not re.search(r"[^A-Za-z0-9]", password):
        return False, "Password must contain at least one special character."

    return True, None

from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from models import db, User


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/api/auth"
)


def user_to_dict(user):

    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "is_admin": bool(user.is_admin),
        "approval_status": user.approval_status
    }

    


# ==========================================
# REGISTER
# ==========================================

@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")
    age_confirmed = data.get("age_confirmed")
    accept_terms = data.get("accept_terms")
    accept_privacy = data.get("accept_privacy")

    if not name:
        return jsonify({
            "error": "Name is required."
        }), 400

    if len(name) > 100:
        return jsonify({
            "error": "Name must be 100 characters or fewer."
        }), 400

    if not email or "@" not in email:
        return jsonify({
            "error": "Enter a valid email address."
        }), 400

    if not isinstance(password, str):
        return jsonify({
        "error": "Invalid password."
    }), 400

    is_valid, password_error = validate_password(password)

    if not is_valid:
        return jsonify({
        "error": password_error
    }), 400

    if age_confirmed is not True:
        return jsonify({
        "error": "You must confirm that you are 18 years of age or older."
    }), 400

    if accept_terms is not True:
        return jsonify({
            "error": "You must accept the Terms & Conditions."
        }), 400

    if accept_privacy is not True:
        return jsonify({
            "error": "You must acknowledge the Privacy Policy."
        }), 400
    
    try:

        user = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),

            age_confirmed=True,
            age_confirmed_at=datetime.utcnow(),

            is_admin=False,
            approval_status="pending",

            terms_accepted=True,
            privacy_accepted=True,

            terms_accepted_at=datetime.utcnow(),
            privacy_accepted_at=datetime.utcnow()
        )
    

        db.session.add(user)
        db.session.commit()

        return jsonify({
            "message": (
                "Registration request submitted successfully. "
                "Please wait for admin approval."
            )
        }), 201

    except Exception:

        db.session.rollback()

        return jsonify({
            "error": "Could not create your account."
        }), 500


# ==========================================
# LOGIN
# ==========================================

@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = str(data.get("email", "")).strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({
            "error": "Email and password are required."
        }), 400

    user = User.query.filter_by(
        email=email
    ).first()

    if not user or not check_password_hash(
        user.password_hash,
        password
    ):
        return jsonify({
            "error": "Incorrect email or password."
        }), 401

    status = (user.approval_status or "").lower()

    if status == "pending":
        return jsonify({
            "error": (
                "Your account is awaiting admin approval. "
                "Please try again later."
            )
        }), 403

    if status == "rejected":
        return jsonify({
            "error": (
                "Your registration request was rejected. "
                "Please contact the administrator."
            )
        }), 403

    if status != "approved":
        return jsonify({
            "error": "Your account is not approved."
        }), 403

    session.clear()

    session["user_id"] = user.id
    session.permanent = True

    return jsonify({
        "message": "Login successful.",
        "user": user_to_dict(user)
    })


# ==========================================
# CURRENT USER
# ==========================================

@auth_bp.route("/me", methods=["GET"])
def current_user():

    user_id = session.get("user_id")

    if not user_id:
        return jsonify({
            "error": "Not logged in."
        }), 401

    user = db.session.get(User, user_id)

    if not user:
        session.clear()

        return jsonify({
            "error": "Account not found."
        }), 401

    if user.approval_status != "approved":
        session.clear()

        return jsonify({
            "error": "Your account is not approved."
        }), 403

    return jsonify({
        "user": user_to_dict(user)
    })


# ==========================================
# LOGOUT
# ==========================================

@auth_bp.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "message": "Logged out successfully."
    })
