// ── AttendX Auth Module ──

const API_BASE = window.location.origin;
let selectedRole = "student";

// ── Toast Notifications ──
function showToast(message, type = "info") {
    const toast = document.getElementById("toast");
    toast.textContent = message;
    toast.className = `toast toast-${type} show`;
    setTimeout(() => toast.classList.remove("show"), 3500);
}

// ── Role Switching ──
function switchRole(role) {
    selectedRole = role;
    document.querySelectorAll(".role-tab").forEach(tab => {
        tab.classList.toggle("active", tab.dataset.role === role);
    });

    const rollGroup = document.getElementById("rollNoGroup");
    if (rollGroup) {
        rollGroup.style.display = role === "teacher" ? "none" : "block";
    }
}

// ── Form Toggle ──
function toggleForm(formType) {
    const loginForm = document.getElementById("loginForm");
    const registerForm = document.getElementById("registerForm");

    if (formType === "register") {
        loginForm.classList.add("hidden");
        registerForm.classList.remove("hidden");
    } else {
        loginForm.classList.remove("hidden");
        registerForm.classList.add("hidden");
    }
}

// ── Login Handler ──
async function handleLogin(e) {
    e.preventDefault();
    const btn = document.getElementById("loginBtn");
    btn.disabled = true;
    btn.textContent = "Signing in...";

    try {
        const res = await fetch(`${API_BASE}/api/login`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                email: document.getElementById("loginEmail").value,
                password: document.getElementById("loginPassword").value,
            }),
        });

        const data = await res.json();

        if (!res.ok) {
            showToast(data.error || "Login failed", "error");
            return;
        }

        // Store token and user info
        localStorage.setItem("token", data.token);
        localStorage.setItem("role", data.role);
        localStorage.setItem("name", data.name);
        localStorage.setItem("user_id", data.user_id);

        showToast("Login successful!", "success");

        // Redirect based on role
        setTimeout(() => {
            if (data.role === "teacher") {
                window.location.href = "/teacher_dashboard.html";
            } else {
                window.location.href = "/student.html";
            }
        }, 500);
    } catch (err) {
        showToast("Network error. Is the server running?", "error");
    } finally {
        btn.disabled = false;
        btn.textContent = "Sign In";
    }
}

// ── Register Handler ──
async function handleRegister(e) {
    e.preventDefault();
    const btn = document.getElementById("regBtn");
    btn.disabled = true;
    btn.textContent = "Creating account...";

    const password = document.getElementById("regPassword").value;
    if (password.length < 6) {
        showToast("Password must be at least 6 characters", "error");
        btn.disabled = false;
        btn.textContent = "Create Account";
        return;
    }

    try {
        const body = {
            name: document.getElementById("regName").value,
            email: document.getElementById("regEmail").value,
            password: password,
            role: selectedRole,
        };

        if (selectedRole === "student") {
            body.roll_no = document.getElementById("regRollNo").value;
        }

        const res = await fetch(`${API_BASE}/api/register`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(body),
        });

        const data = await res.json();

        if (!res.ok) {
            showToast(data.error || "Registration failed", "error");
            return;
        }

        showToast("Account created! Please sign in.", "success");
        toggleForm("login");
    } catch (err) {
        showToast("Network error. Is the server running?", "error");
    } finally {
        btn.disabled = false;
        btn.textContent = "Create Account";
    }
}

// ── Auth Check ──
function checkAuth() {
    const token = localStorage.getItem("token");
    const role = localStorage.getItem("role");

    if (token && role) {
        if (role === "teacher") {
            window.location.href = "/teacher_dashboard.html";
        } else {
            window.location.href = "/student.html";
        }
    }
}

function logout() {
    localStorage.clear();
    window.location.href = "/";
}

function getAuthHeaders() {
    return {
        "Content-Type": "application/json",
        Authorization: `Bearer ${localStorage.getItem("token")}`,
    };
}

// Auto-redirect if already logged in
if (window.location.pathname === "/" || window.location.pathname === "/index.html") {
    checkAuth();
}
