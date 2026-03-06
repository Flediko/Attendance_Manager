// ── AttendX Student Module ──

const API = window.location.origin;
let joinedSessionId = null;

// ── Init ──
document.addEventListener("DOMContentLoaded", () => {
    const role = localStorage.getItem("role");
    if (role !== "student") {
        window.location.href = "/";
        return;
    }

    const name = localStorage.getItem("name") || "Student";
    document.getElementById("userName").textContent = name;
    document.getElementById("userAvatar").textContent = name.charAt(0).toUpperCase();

    // Check URL for session ID
    const params = new URLSearchParams(window.location.search);
    const sid = params.get("session");
    if (sid) {
        document.getElementById("sessionInput").value = sid;
        joinSession();
    }
});

// ── Join Session ──
async function joinSession() {
    const sessionId = document.getElementById("sessionInput").value.trim();
    if (!sessionId) {
        showToast("Please enter a session ID", "error");
        return;
    }

    try {
        const res = await fetch(`${API}/api/session/${sessionId}`, {
            headers: getAuthHeaders(),
        });

        const data = await res.json();

        if (!res.ok) {
            showToast(data.error || "Session not found", "error");
            return;
        }

        const session = data.session;
        if (!session.active) {
            showToast("This session has ended", "error");
            return;
        }

        joinedSessionId = sessionId;
        document.getElementById("sessionSubject").textContent = session.subject;
        document.getElementById("attendanceCard").style.display = "block";
        showToast(`Joined session: ${session.subject}`, "success");

    } catch (err) {
        showToast("Error joining session", "error");
    }
}

// ── Mark Attendance ──
async function markAttendance() {
    if (!joinedSessionId) {
        showToast("Please join a session first", "error");
        return;
    }

    const btn = document.getElementById("markBtn");
    btn.disabled = true;
    btn.textContent = "📍 Detecting location...";

    try {
        const pos = await getLocation();
        btn.textContent = "⏳ Submitting...";

        const res = await fetch(`${API}/api/attendance/mark`, {
            method: "POST",
            headers: getAuthHeaders(),
            body: JSON.stringify({
                session_id: joinedSessionId,
                lat: pos.latitude,
                lng: pos.longitude,
            }),
        });

        const data = await res.json();

        if (!res.ok) {
            showToast(data.error || "Failed to mark attendance", "error");
            resetMarkBtn();
            return;
        }

        // Show result
        const statusIcon = document.getElementById("statusIcon");
        const statusText = document.getElementById("statusText");
        const statusSubtext = document.getElementById("statusSubtext");
        const resultInfo = document.getElementById("resultInfo");
        const distanceValue = document.getElementById("distanceValue");

        if (data.status === "present") {
            statusIcon.className = "status-icon present";
            statusIcon.textContent = "✓";
            statusText.textContent = "Marked Present!";
            statusSubtext.textContent = "Your attendance has been recorded successfully.";
            showToast("You are marked PRESENT! ✓", "success");
        } else {
            statusIcon.className = "status-icon absent";
            statusIcon.textContent = "✕";
            statusText.textContent = "Marked Absent";
            statusSubtext.textContent = "You appear to be outside the session area. Contact your teacher if this is incorrect.";
            showToast("You are marked ABSENT. You may be too far from the class.", "error");
        }

        distanceValue.textContent = `${data.distance_m} meters`;
        resultInfo.classList.remove("hidden");

        btn.textContent = "✅ Attendance Submitted";
        btn.disabled = true;

    } catch (err) {
        showToast("Location access is required to mark attendance", "error");
        resetMarkBtn();
    }
}

function resetMarkBtn() {
    const btn = document.getElementById("markBtn");
    btn.disabled = false;
    btn.textContent = "📍 Mark My Attendance";
}

// ── Geolocation ──
function getLocation() {
    return new Promise((resolve, reject) => {
        if (!navigator.geolocation) {
            reject(new Error("Geolocation not supported"));
            return;
        }
        navigator.geolocation.getCurrentPosition(
            pos => resolve(pos.coords),
            err => reject(err),
            { enableHighAccuracy: true, timeout: 10000 }
        );
    });
}
