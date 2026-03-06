import streamlit as st
import requests
import json

# ── Page Config ──
st.set_page_config(
    page_title="AttendX — Session Manager",
    page_icon="📍",
    layout="centered",
)

# ── Custom Styling ──
st.markdown("""
<style>
    .stApp {
        background: linear-gradient(135deg, #0a0e1a 0%, #1a1a2e 50%, #16213e 100%);
    }
    .main-header {
        text-align: center;
        padding: 20px 0 30px;
    }
    .main-header h1 {
        background: linear-gradient(135deg, #6366f1, #8b5cf6, #a78bfa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.5rem;
        font-weight: 800;
    }
    .session-link-box {
        background: rgba(99, 102, 241, 0.1);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 12px;
        padding: 20px;
        margin: 16px 0;
        text-align: center;
    }
    .link-text {
        font-family: monospace;
        font-size: 0.9rem;
        word-break: break-all;
        color: #a78bfa;
    }
    .success-box {
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-radius: 12px;
        padding: 16px;
        margin-top: 16px;
    }
</style>
""", unsafe_allow_html=True)

# ── Config ──
BACKEND_URL = "http://localhost:5000"

# ── Header ──
st.markdown('<div class="main-header"><h1>📍 AttendX</h1><p style="color: #94a3b8;">Smart Attendance Session Manager</p></div>', unsafe_allow_html=True)

# ── Sidebar: Teacher Login ──
st.sidebar.header("🔐 Teacher Login")
login_email = st.sidebar.text_input("Email", placeholder="teacher@university.edu")
login_password = st.sidebar.text_input("Password", type="password")
login_btn = st.sidebar.button("Login", use_container_width=True)

# Session state
if "token" not in st.session_state:
    st.session_state.token = None
if "teacher_name" not in st.session_state:
    st.session_state.teacher_name = None
if "session_id" not in st.session_state:
    st.session_state.session_id = None

# ── Login ──
if login_btn:
    try:
        res = requests.post(f"{BACKEND_URL}/api/login", json={
            "email": login_email,
            "password": login_password,
        })
        data = res.json()
        if res.status_code == 200 and data.get("role") == "teacher":
            st.session_state.token = data["token"]
            st.session_state.teacher_name = data["name"]
            st.sidebar.success(f"Welcome, {data['name']}! 👋")
        elif data.get("role") != "teacher":
            st.sidebar.error("Only teachers can use this app.")
        else:
            st.sidebar.error(data.get("error", "Login failed"))
    except requests.exceptions.ConnectionError:
        st.sidebar.error("Cannot connect to backend. Is the Flask server running?")

# ── Main Content ──
if st.session_state.token:
    st.markdown(f"### 👋 Hello, {st.session_state.teacher_name}")

    # ── Start New Session ──
    st.markdown("---")
    st.subheader("🚀 Start a New Session")

    col1, col2 = st.columns(2)
    with col1:
        subject = st.text_input("Subject Name", placeholder="e.g., Data Structures")
    with col2:
        radius = st.number_input("Detection Radius (meters)", min_value=10, max_value=1000, value=100)

    st.info("📍 **Location**: Since this is a Streamlit form, enter the latitude and longitude of the classroom manually. You can get these from Google Maps.")

    col3, col4 = st.columns(2)
    with col3:
        center_lat = st.number_input("Center Latitude", value=0.0, format="%.6f")
    with col4:
        center_lng = st.number_input("Center Longitude", value=0.0, format="%.6f")

    if st.button("▶ Start Session", type="primary", use_container_width=True):
        if not subject:
            st.error("Please enter a subject name")
        elif center_lat == 0.0 and center_lng == 0.0:
            st.warning("Please enter valid coordinates (lat/lng both 0 is unlikely)")
        else:
            try:
                res = requests.post(f"{BACKEND_URL}/api/session/start", json={
                    "subject": subject,
                    "center_lat": center_lat,
                    "center_lng": center_lng,
                    "radius_m": radius,
                }, headers={
                    "Authorization": f"Bearer {st.session_state.token}",
                    "Content-Type": "application/json",
                })
                data = res.json()
                if res.status_code == 201:
                    st.session_state.session_id = data["session_id"]
                    st.success("✅ Session started successfully!")
                else:
                    st.error(data.get("error", "Failed to start session"))
            except requests.exceptions.ConnectionError:
                st.error("Cannot connect to backend server.")

    # ── Generated Link ──
    if st.session_state.session_id:
        st.markdown("---")
        st.subheader("🔗 Share Attendance Link")

        attendance_link = f"{BACKEND_URL}/student.html?session={st.session_state.session_id}"

        st.markdown(f"""
        <div class="session-link-box">
            <p style="color: #94a3b8; margin-bottom: 8px;">Send this link to students:</p>
            <p class="link-text">{attendance_link}</p>
        </div>
        """, unsafe_allow_html=True)

        st.code(attendance_link, language=None)

        st.markdown(f"""
        <div class="success-box">
            <p>📋 <strong>Session ID:</strong> <code>{st.session_state.session_id}</code></p>
            <p>📡 <strong>Subject:</strong> {subject if subject else "—"}</p>
            <p>📏 <strong>Radius:</strong> {radius}m</p>
        </div>
        """, unsafe_allow_html=True)

        # ── Live Attendance Count ──
        st.markdown("---")
        st.subheader("📊 Live Attendance")

        if st.button("🔄 Refresh Attendance Count"):
            pass  # triggers rerun

        try:
            res = requests.get(
                f"{BACKEND_URL}/api/attendance/present/{st.session_state.session_id}",
                headers={"Authorization": f"Bearer {st.session_state.token}"},
            )
            data = res.json()
            if res.status_code == 200:
                col_a, col_b = st.columns(2)
                with col_a:
                    st.metric("Present Students", data.get("count", 0))
                with col_b:
                    roll_nos = data.get("present_roll_nos", [])
                    st.metric("Roll Numbers", ", ".join(roll_nos) if roll_nos else "None yet")
        except:
            st.warning("Could not fetch attendance data")

        # Stop session
        st.markdown("---")
        if st.button("⏹ Stop Session", type="secondary", use_container_width=True):
            try:
                res = requests.post(f"{BACKEND_URL}/api/session/stop", json={
                    "session_id": st.session_state.session_id,
                }, headers={
                    "Authorization": f"Bearer {st.session_state.token}",
                    "Content-Type": "application/json",
                })
                if res.status_code == 200:
                    st.session_state.session_id = None
                    st.success("Session stopped.")
                    st.rerun()
            except:
                st.error("Error stopping session")

else:
    st.markdown("""
    <div style="text-align: center; padding: 60px 20px; color: #64748b;">
        <p style="font-size: 3rem; margin-bottom: 16px;">🔐</p>
        <h3>Login Required</h3>
        <p>Use the sidebar to login with your teacher credentials.</p>
        <p style="font-size: 0.85rem; margin-top: 12px;">If you don't have an account, register on the main web app first.</p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown('<p style="text-align: center; color: #64748b; font-size: 0.8rem;">AttendX — Smart Attendance with Location Intelligence</p>', unsafe_allow_html=True)
