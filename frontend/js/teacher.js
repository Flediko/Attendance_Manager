// ── AttendX Teacher Dashboard Module ──

const API = window.location.origin;
let currentSessionId = null;
let refreshInterval = null;

// ── Init ──
document.addEventListener("DOMContentLoaded", () => {
    const role = localStorage.getItem("role");
    if (role !== "teacher") {
        window.location.href = "/";
        return;
    }

    // Set user info
    const name = localStorage.getItem("name") || "Teacher";
    document.getElementById("userName").textContent = name;
    document.getElementById("userAvatar").textContent = name.charAt(0).toUpperCase();

    loadActiveSession();
    loadSessionHistory();
});

// ── Start Session ──
async function startSession(e) {
    e.preventDefault();
    const btn = document.getElementById("startBtn");
    btn.disabled = true;
    btn.textContent = "Detecting location...";

    try {
        const pos = await getLocation();
        btn.textContent = "Starting session...";

        const res = await fetch(`${API}/api/session/start`, {
            method: "POST",
            headers: getAuthHeaders(),
            body: JSON.stringify({
                subject: document.getElementById("subjectInput").value,
                center_lat: pos.latitude,
                center_lng: pos.longitude,
                radius_m: parseInt(document.getElementById("radiusInput").value),
            }),
        });

        const data = await res.json();
        if (!res.ok) {
            showToast(data.error || "Failed to start session", "error");
            return;
        }

        showToast("Session started! 🎉", "success");
        currentSessionId = data.session_id;
        loadActiveSession();
        loadSessionHistory();

        // Auto-refresh attendance every 5 seconds
        if (refreshInterval) clearInterval(refreshInterval);
        refreshInterval = setInterval(refreshAttendance, 5000);

    } catch (err) {
        showToast("Location access required to start session", "error");
    } finally {
        btn.disabled = false;
        btn.textContent = "▶ Start Session";
    }
}

// ── Stop Session ──
async function stopSession() {
    try {
        const res = await fetch(`${API}/api/session/stop`, {
            method: "POST",
            headers: getAuthHeaders(),
            body: JSON.stringify({ session_id: currentSessionId }),
        });

        if (!res.ok) {
            const data = await res.json();
            showToast(data.error || "Failed to stop session", "error");
            return;
        }

        showToast("Session ended", "info");
        currentSessionId = null;

        if (refreshInterval) {
            clearInterval(refreshInterval);
            refreshInterval = null;
        }

        loadActiveSession();
        loadSessionHistory();
    } catch (err) {
        showToast("Error stopping session", "error");
    }
}

// ── Load Active Session ──
async function loadActiveSession() {
    try {
        const res = await fetch(`${API}/api/session/active`, {
            headers: getAuthHeaders(),
        });

        const data = await res.json();

        if (data.session && data.session.active) {
            const session = data.session;
            currentSessionId = session._id;

            document.getElementById("noSessionView").classList.add("hidden");
            document.getElementById("activeSessionView").classList.remove("hidden");
            document.getElementById("activeSubject").textContent = session.subject;
            document.getElementById("activeLocation").textContent =
                `${session.center_lat.toFixed(4)}, ${session.center_lng.toFixed(4)}`;
            document.getElementById("activeRadius").textContent = session.radius_m;
            document.getElementById("activeTime").textContent = new Date(session.created_at).toLocaleTimeString();
            document.getElementById("sessionIdDisplay").value = session._id;

            document.getElementById("statSession").textContent = session.subject;
            document.getElementById("statRadius").textContent = `${session.radius_m}m`;

            // Start auto-refresh
            if (refreshInterval) clearInterval(refreshInterval);
            refreshInterval = setInterval(refreshAttendance, 5000);

            refreshAttendance();
        } else {
            currentSessionId = null;
            document.getElementById("noSessionView").classList.remove("hidden");
            document.getElementById("activeSessionView").classList.add("hidden");
            document.getElementById("statSession").textContent = "—";
            document.getElementById("statRadius").textContent = "—";
            document.getElementById("statPresent").textContent = "0";
            document.getElementById("statTotal").textContent = "0";
        }
    } catch (err) {
        console.error("Failed to load active session:", err);
    }
}

// ── Load Session History ──
async function loadSessionHistory() {
    try {
        const res = await fetch(`${API}/api/sessions`, {
            headers: getAuthHeaders(),
        });

        const data = await res.json();
        const container = document.getElementById("sessionHistory");

        if (!data.sessions || data.sessions.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">📂</div>
                    <p>No past sessions yet</p>
                </div>`;
            return;
        }

        container.innerHTML = data.sessions.map(s => `
            <div class="session-card ${s.active ? 'active-session' : ''}" onclick="viewSessionAttendance('${s._id}')">
                <div class="flex items-center justify-between">
                    <h4>${escapeHtml(s.subject)}</h4>
                    <span class="badge ${s.active ? 'badge-active' : 'badge-ended'}">${s.active ? '● LIVE' : 'Ended'}</span>
                </div>
                <div class="session-meta">
                    <span>🕐 ${new Date(s.created_at).toLocaleString()}</span>
                    <span>📏 ${s.radius_m}m</span>
                </div>
            </div>
        `).join("");

    } catch (err) {
        console.error("Failed to load sessions:", err);
    }
}

// ── Refresh Attendance ──
async function refreshAttendance() {
    const sessionId = currentSessionId;
    if (!sessionId) return;

    try {
        const res = await fetch(`${API}/api/attendance/${sessionId}`, {
            headers: getAuthHeaders(),
        });

        const data = await res.json();
        const records = data.attendance || [];
        const container = document.getElementById("attendanceContent");

        const presentCount = records.filter(r => r.status === "present").length;
        document.getElementById("statPresent").textContent = presentCount;
        document.getElementById("statTotal").textContent = records.length;

        if (records.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">⏳</div>
                    <p>Waiting for students to mark attendance...</p>
                    <div class="spinner"></div>
                </div>`;
            return;
        }

        container.innerHTML = `
            <div class="table-wrapper">
                <table>
                    <thead>
                        <tr>
                            <th>Roll No</th>
                            <th>Status</th>
                            <th>Marked By</th>
                            <th>Distance</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${records.map(r => `
                            <tr>
                                <td><strong>${escapeHtml(r.roll_no || 'N/A')}</strong></td>
                                <td>
                                    <span class="badge ${r.status === 'present' ? 'badge-present' : 'badge-absent'}">
                                        ${r.status === 'present' ? '✓' : '✕'} ${r.status}
                                    </span>
                                </td>
                                <td style="color: var(--text-muted); font-size: 0.85rem;">${r.marked_by}</td>
                                <td style="font-size: 0.85rem;">${r.lat ? `${r.lat.toFixed(4)}, ${r.lng.toFixed(4)}` : '—'}</td>
                                <td>
                                    <button class="btn btn-sm ${r.status === 'present' ? 'btn-danger' : 'btn-success'}"
                                        onclick="toggleStatus('${sessionId}', '${r.student_id}', '${r.status === 'present' ? 'absent' : 'present'}')">
                                        ${r.status === 'present' ? 'Mark Absent' : 'Mark Present'}
                                    </button>
                                </td>
                            </tr>
                        `).join("")}
                    </tbody>
                </table>
            </div>`;

    } catch (err) {
        console.error("Failed to refresh attendance:", err);
    }
}

// ── View Historical Session Attendance ──
function viewSessionAttendance(sessionId) {
    currentSessionId = sessionId;
    refreshAttendance();
    showToast("Viewing attendance for this session", "info");
}

// ── Toggle Student Status ──
async function toggleStatus(sessionId, studentId, newStatus) {
    try {
        const res = await fetch(`${API}/api/attendance/update`, {
            method: "PUT",
            headers: getAuthHeaders(),
            body: JSON.stringify({
                session_id: sessionId,
                student_id: studentId,
                status: newStatus,
            }),
        });

        if (!res.ok) {
            showToast("Failed to update status", "error");
            return;
        }

        showToast(`Marked as ${newStatus}`, "success");
        refreshAttendance();
    } catch (err) {
        showToast("Error updating attendance", "error");
    }
}

// ── Show Present Roll Numbers ──
async function showPresentRollNos() {
    if (!currentSessionId) {
        showToast("No active session selected", "error");
        return;
    }

    try {
        const res = await fetch(`${API}/api/attendance/present/${currentSessionId}`, {
            headers: getAuthHeaders(),
        });

        const data = await res.json();
        const list = document.getElementById("rollList");
        const count = document.getElementById("rollCount");

        if (data.present_roll_nos && data.present_roll_nos.length > 0) {
            list.innerHTML = data.present_roll_nos.map((rn, i) =>
                `<span class="roll-chip" style="animation-delay: ${i * 0.05}s">${escapeHtml(rn)}</span>`
            ).join("");
            count.textContent = data.count;
        } else {
            list.innerHTML = '<p class="text-muted">No students marked present yet</p>';
            count.textContent = "0";
        }

        document.getElementById("rollModal").classList.add("active");
    } catch (err) {
        showToast("Error fetching present roll numbers", "error");
    }
}

// ── Copy Session ID ──
function copySessionId() {
    const input = document.getElementById("sessionIdDisplay");
    navigator.clipboard.writeText(input.value).then(() => {
        showToast("Session ID copied!", "success");
    });
}

// ── Modal ──
function closeModal(id) {
    document.getElementById(id).classList.remove("active");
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

// ── Utility ──
function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}
