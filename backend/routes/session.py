from flask import Blueprint, request, jsonify
import jwt
from functools import wraps
from config import JWT_SECRET
from models import (
    create_session,
    stop_session,
    get_active_session,
    get_session_by_id,
    get_sessions_by_teacher,
)

session_bp = Blueprint("session", __name__)


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization", "").replace("Bearer ", "")
        if not token:
            return jsonify({"error": "Token is missing"}), 401
        try:
            data = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            request.user = data
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
        return f(*args, **kwargs)
    return decorated


@session_bp.route("/api/session/start", methods=["POST"])
@token_required
def start_session():
    if request.user["role"] != "teacher":
        return jsonify({"error": "Only teachers can start sessions"}), 403

    data = request.json
    subject = data.get("subject")
    center_lat = data.get("center_lat")
    center_lng = data.get("center_lng")
    radius_m = data.get("radius_m", 100)

    if not all([subject, center_lat is not None, center_lng is not None]):
        return jsonify({"error": "Subject, center_lat, center_lng are required"}), 400

    # Stop any existing active session first
    existing = get_active_session(request.user["user_id"])
    if existing:
        stop_session(str(existing["_id"]))

    session_id = create_session(
        teacher_id=request.user["user_id"],
        subject=subject,
        center_lat=float(center_lat),
        center_lng=float(center_lng),
        radius_m=float(radius_m),
    )

    return jsonify({
        "message": "Session started",
        "session_id": session_id,
    }), 201


@session_bp.route("/api/session/stop", methods=["POST"])
@token_required
def end_session():
    if request.user["role"] != "teacher":
        return jsonify({"error": "Only teachers can stop sessions"}), 403

    data = request.json
    session_id = data.get("session_id")

    if not session_id:
        # Stop active session
        active = get_active_session(request.user["user_id"])
        if active:
            session_id = str(active["_id"])
        else:
            return jsonify({"error": "No active session found"}), 404

    stop_session(session_id)
    return jsonify({"message": "Session stopped"}), 200


@session_bp.route("/api/session/active", methods=["GET"])
@token_required
def active_session():
    teacher_id = request.args.get("teacher_id", request.user["user_id"])
    session = get_active_session(teacher_id)
    if not session:
        return jsonify({"session": None}), 200

    session["_id"] = str(session["_id"])
    session["created_at"] = session["created_at"].isoformat()
    return jsonify({"session": session}), 200


@session_bp.route("/api/session/<session_id>", methods=["GET"])
@token_required
def get_session(session_id):
    session = get_session_by_id(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    session["_id"] = str(session["_id"])
    session["created_at"] = session["created_at"].isoformat()
    return jsonify({"session": session}), 200


@session_bp.route("/api/sessions", methods=["GET"])
@token_required
def list_sessions():
    if request.user["role"] != "teacher":
        return jsonify({"error": "Only teachers can list sessions"}), 403

    sessions = get_sessions_by_teacher(request.user["user_id"])
    for s in sessions:
        s["_id"] = str(s["_id"])
        s["created_at"] = s["created_at"].isoformat()
    return jsonify({"sessions": sessions}), 200
