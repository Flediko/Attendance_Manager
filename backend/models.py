from pymongo import MongoClient
from config import MONGO_URI, DB_NAME
from bson.objectid import ObjectId
from datetime import datetime

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

# Collections
users_col = db["users"]
sessions_col = db["sessions"]
attendance_col = db["attendance"]

# Ensure indexes
users_col.create_index("email", unique=True)
sessions_col.create_index("teacher_id")
attendance_col.create_index([("session_id", 1), ("student_id", 1)], unique=True)


# ──────────────────────────── User helpers ────────────────────────────

def create_user(name, email, password_hash, role, roll_no=None):
    """Insert a new user document."""
    doc = {
        "name": name,
        "email": email,
        "password_hash": password_hash,
        "role": role,  # "teacher" | "student"
        "roll_no": roll_no,
        "created_at": datetime.utcnow(),
    }
    result = users_col.insert_one(doc)
    return str(result.inserted_id)


def find_user_by_email(email):
    return users_col.find_one({"email": email})


def find_user_by_id(user_id):
    return users_col.find_one({"_id": ObjectId(user_id)})


# ──────────────────────────── Session helpers ─────────────────────────

def create_session(teacher_id, subject, center_lat, center_lng, radius_m):
    doc = {
        "teacher_id": teacher_id,
        "subject": subject,
        "center_lat": center_lat,
        "center_lng": center_lng,
        "radius_m": radius_m,
        "active": True,
        "created_at": datetime.utcnow(),
    }
    result = sessions_col.insert_one(doc)
    return str(result.inserted_id)


def stop_session(session_id):
    sessions_col.update_one(
        {"_id": ObjectId(session_id)},
        {"$set": {"active": False}}
    )


def get_active_session(teacher_id):
    return sessions_col.find_one({"teacher_id": teacher_id, "active": True})


def get_session_by_id(session_id):
    return sessions_col.find_one({"_id": ObjectId(session_id)})


def get_sessions_by_teacher(teacher_id):
    return list(sessions_col.find({"teacher_id": teacher_id}).sort("created_at", -1))


# ──────────────────────────── Attendance helpers ──────────────────────

def mark_attendance(session_id, student_id, roll_no, lat, lng, status, marked_by="knn"):
    doc = {
        "session_id": session_id,
        "student_id": student_id,
        "roll_no": roll_no,
        "lat": lat,
        "lng": lng,
        "status": status,  # "present" | "absent"
        "marked_by": marked_by,  # "knn" | "manual"
        "timestamp": datetime.utcnow(),
    }
    # Upsert so a student can re-submit
    attendance_col.update_one(
        {"session_id": session_id, "student_id": student_id},
        {"$set": doc},
        upsert=True,
    )
    return True


def get_attendance_for_session(session_id):
    return list(attendance_col.find({"session_id": session_id}))


def update_attendance_status(session_id, student_id, new_status):
    attendance_col.update_one(
        {"session_id": session_id, "student_id": student_id},
        {"$set": {"status": new_status, "marked_by": "manual"}}
    )


def get_present_roll_nos(session_id):
    records = attendance_col.find({"session_id": session_id, "status": "present"})
    return [r["roll_no"] for r in records]
