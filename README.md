# 📍 AttendX — Smart Attendance Management System

A web-based attendance system where teachers start sessions, students mark attendance via geolocation, and a **KNN-based proximity algorithm** auto-validates their presence. Built with Flask, MongoDB, and vanilla HTML/CSS/JS.

---

## ✨ Features

- **KNN Proximity Detection** — Students are auto-marked present/absent based on their GPS distance from the class center
- **Teacher Dashboard** — Start/stop sessions, view live attendance, manually override student status
- **Present Roll Numbers** — One-click button to see all present roll numbers
- **Student Portal** — Join session by ID, mark attendance with one tap
- **Streamlit Form** — Easy session creation with shareable attendance links
- **Modern UI** — Dark glassmorphism design with smooth animations

---

## 🛠 Tech Stack

| Layer      | Technology               |
|------------|--------------------------|
| Frontend   | HTML, CSS, JavaScript    |
| Backend    | Python (Flask)           |
| Database   | MongoDB                  |
| ML Engine  | scikit-learn (KNN)       |
| Form/Links | Streamlit                |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- MongoDB running on `localhost:27017`
- pip

### Installation

```bash
# Clone the repo
git clone <repo-url>
cd AttendX

# Install Python dependencies
pip install -r backend/requirements.txt
pip install streamlit
```

### Run the Backend

```bash
cd backend
python app.py
```

Server starts at `http://localhost:5000`

### Run the Streamlit App (optional)

```bash
streamlit run streamlit_app/app.py
```

Opens at `http://localhost:8501`

---

## 📖 Usage

### For Teachers
1. Register as a **Teacher** on the login page
2. Start a session from the dashboard (auto-detects your location)
3. Share the **Session ID** with students
4. View live attendance — toggle present/absent for any student
5. Click **"Present Roll Nos"** to see all present students

### For Students
1. Register as a **Student** (with roll number)
2. Enter the Session ID provided by the teacher
3. Click **"Mark My Attendance"** — your location is checked via KNN
4. Result: ✓ Present or ✕ Absent (based on proximity)

---

## 📁 Project Structure

```
AttendX/
├── backend/
│   ├── app.py                # Flask server
│   ├── config.py             # Configuration
│   ├── models.py             # MongoDB models
│   ├── knn_engine.py         # KNN proximity logic
│   └── routes/
│       ├── auth.py           # Auth endpoints
│       ├── session.py        # Session endpoints
│       └── attendance.py     # Attendance endpoints
├── frontend/
│   ├── index.html            # Login / Register
│   ├── teacher_dashboard.html
│   ├── student.html
│   ├── css/style.css
│   └── js/
│       ├── auth.js
│       ├── teacher.js
│       └── student.js
├── streamlit_app/
│   └── app.py                # Streamlit form
└── README.md
```

---

## 🔬 How KNN Attendance Works

1. Teacher starts a session → center coordinates + radius saved
2. Student submits their GPS location
3. **Haversine distance** calculated between student and session center
4. If within radius → **Present**
5. If borderline (1x–2x radius) → **KNN check** against existing present students
6. If too far (>2x radius) → **Absent**

The teacher can always manually override any decision from the dashboard.

---

## 📄 License

MIT
