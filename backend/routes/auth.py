from flask import Blueprint, request, jsonify
import bcrypt
import jwt
import datetime
from models import create_user, find_user_by_email
from config import JWT_SECRET, JWT_EXPIRY_HOURS

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/api/register", methods=["POST"])
def register():
    data = request.json
    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    role = data.get("role", "student")
    roll_no = data.get("roll_no")

    if not all([name, email, password]):
        return jsonify({"error": "Name, email and password are required"}), 400

    if role == "student" and not roll_no:
        return jsonify({"error": "Roll number is required for students"}), 400

    # Check if user already exists
    if find_user_by_email(email):
        return jsonify({"error": "Email already registered"}), 409

    password_hash = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    user_id = create_user(name, email, password_hash, role, roll_no)

    return jsonify({"message": "Registered successfully", "user_id": user_id}), 201


@auth_bp.route("/api/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email")
    password = data.get("password")

    if not all([email, password]):
        return jsonify({"error": "Email and password are required"}), 400

    user = find_user_by_email(email)
    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    if not bcrypt.checkpw(password.encode("utf-8"), user["password_hash"].encode("utf-8")):
        return jsonify({"error": "Invalid credentials"}), 401

    token = jwt.encode(
        {
            "user_id": str(user["_id"]),
            "role": user["role"],
            "name": user["name"],
            "email": user["email"],
            "roll_no": user.get("roll_no"),
            "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=JWT_EXPIRY_HOURS),
        },
        JWT_SECRET,
        algorithm="HS256",
    )

    return jsonify({
        "token": token,
        "role": user["role"],
        "name": user["name"],
        "user_id": str(user["_id"]),
    }), 200
