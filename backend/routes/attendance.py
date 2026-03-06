from flask import Blueprint, request, jsonify
import jwt
from functools import wraps
from config import JWT_SECRET
from models import (
    mark_attendance,
    get_attendance_for_session,
    update_attendance_status,
    get_present_roll_nos,
    get_session_by_id,
    find_user_by_id,
)
from knn_engine import knn_predict_presence

attendance_bp = Blueprint("attendance", __name__)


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


@attendance_bp.route("/api/attendance/mark", methods=["POST"])
@token_required
def mark():
    data = request.json
    session_id = data.get("session_id")
    lat = data.get("lat")
    lng = data.get("lng")

    if not all([session_id, lat is not None, lng is not None]):
        return jsonify({"error": "session_id, lat, lng are required"}), 400

    # Get session info
    session = get_session_by_id(session_id)
    if not session:
        return jsonify({"error": "Session not found"}), 404
    if not session.get("active"):
        return jsonify({"error": "Session is no longer active"}), 400

    # Get existing present student locations for KNN
    existing_records = get_attendance_for_session(session_id)
    existing_locs = [
        (r["lat"], r["lng"])
        for r in existing_records
        if r["status"] == "present"
    ]

    # Run KNN proximity check
    status, distance = knn_predict_presence(
        student_lat=float(lat),
        student_lng=float(lng),
        center_lat=session["center_lat"],
        center_lng=session["center_lng"],
        radius_m=session["radius_m"],
        existing_locations=existing_locs,
    )

    roll_no = request.user.get("roll_no", "N/A")
    mark_attendance(
        session_id=session_id,
        student_id=request.user["user_id"],
        roll_no=roll_no,
        lat=float(lat),
        lng=float(lng),
        status=status,
        marked_by="knn",
    )

    return jsonify({
        "status": status,
        "distance_m": distance,
        "message": f"You are marked as {status}",
    }), 200


@attendance_bp.route("/api/attendance/<session_id>", methods=["GET"])
@token_required
def get_attendance(session_id):
    records = get_attendance_for_session(session_id)
    for r in records:
        r["_id"] = str(r["_id"])
        r["timestamp"] = r["timestamp"].isoformat() if r.get("timestamp") else None
    return jsonify({"attendance": records}), 200


@attendance_bp.route("/api/attendance/update", methods=["PUT"])
@token_required
def update_status():
    if request.user["role"] != "teacher":
        return jsonify({"error": "Only teachers can update attendance"}), 403

    data = request.json
    session_id = data.get("session_id")
    student_id = data.get("student_id")
    new_status = data.get("status")

    if not all([session_id, student_id, new_status]):
        return jsonify({"error": "session_id, student_id, status are required"}), 400

    update_attendance_status(session_id, student_id, new_status)
    return jsonify({"message": "Attendance updated"}), 200


@attendance_bp.route("/api/attendance/present/<session_id>", methods=["GET"])
@token_required
def present_students(session_id):
    roll_nos = get_present_roll_nos(session_id)
    return jsonify({"present_roll_nos": roll_nos, "count": len(roll_nos)}), 200
