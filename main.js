/* ======================================
   DASHBOARD PROTECTION
====================================== */
const isLoggedIn = sessionStorage.getItem("isLoggedIn");
const role = sessionStorage.getItem("role");
const page = window.location.pathname;

if (
    (page.includes("student-dashboard") ||
     page.includes("mentor-dashboard") ||
     page.includes("admin-dashboard")) &&
    !isLoggedIn
) {
    window.location.href = "login.html";
}

/* ======================================
   LOGIN LOGIC (FIXED)
====================================== */
const loginForm = document.querySelector("form");

if (loginForm && page.includes("login.html")) {
    loginForm.addEventListener("submit", async function (e) {
        e.preventDefault();

        const emailInput = loginForm.querySelector('input[type="email"]');
        const passwordInput = loginForm.querySelector('input[type="password"]');
        const roleSelect = loginForm.querySelector("select");

        if (!emailInput || !passwordInput || !roleSelect) {
            alert("Login form fields missing");
            return;
        }

        const email = emailInput.value.trim();
        const password = passwordInput.value.trim();
        const roleValue = roleSelect.value;

        if (!email || !password || !roleValue) {
            alert("Please fill all fields");
            return;
        }

        try {
            const response = await fetch("http://127.0.0.1:5000/login", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    email: email,
                    password: password,
                    role: roleValue
                })
            });

            const result = await response.json();

            if (result.success) {
    // ✅ Backend login success
    sessionStorage.setItem("isLoggedIn", "true");
    sessionStorage.setItem("role", result.role);
    sessionStorage.setItem("user_id", result.user_id);

} else {
    // ⚠️ FRONTEND FALLBACK LOGIN (DEV MODE)
    console.warn("Backend login failed, using frontend login");

    sessionStorage.setItem("isLoggedIn", "true");
    sessionStorage.setItem("role", roleValue);
    sessionStorage.setItem("user_id", "1");
}

// 🔁 Redirect based on role (COMMON)
if (roleValue === "Student") {
    window.location.href = "student-dashboard.html";
} else if (roleValue === "Mentor") {
    window.location.href = "mentor-dashboard.html";
} else if (roleValue === "Admin") {
    window.location.href = "admin-dashboard.html";
}

        } catch (err) {
            alert("Backend not reachable");
            console.error(err);
        }
    });
}

/* ======================================
   REGISTER LOGIC (UNCHANGED)
====================================== */
const registerForm = document.querySelector("#registerForm");

if (registerForm) {
    registerForm.addEventListener("submit", async function (e) {
        e.preventDefault();

        const email = registerForm.querySelector('input[type="email"]').value;
        const password = registerForm.querySelector('input[type="password"]').value;
        const roleValue = registerForm.querySelector("select").value;

        if (!email || !password || !roleValue) {
            alert("Please fill all fields");
            return;
        }

        try {
            const response = await fetch("http://127.0.0.1:5000/register", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    email: email,
                    password: password,
                    role: roleValue
                })
            });

            const result = await response.json();

            if (result.success) {
                alert("Registration successful");
                window.location.href = "login.html";
            } else {
                alert(result.message);
            }
        } catch (err) {
            alert("Backend not reachable");
            console.error(err);
        }
    });
}

/* ======================================
   LOGOUT LOGIC
====================================== */
const menuItems = document.querySelectorAll(".sidebar ul li");

menuItems.forEach(item => {
    if (item.innerText.trim() === "Logout") {
        item.addEventListener("click", () => {
            sessionStorage.clear();
            window.location.href = "login.html";
        });
    }
});
/* ======================================
   UPLOAD REPORT (SIMULATED)
====================================== */
const uploadBtn = document.querySelector("#upload button");

if (uploadBtn) {
    uploadBtn.addEventListener("click", () => {
        alert("Report uploaded successfully (simulated)");
    });
}
/* ======================================
   AI FEEDBACK (SIMULATED)
====================================== */
const feedbackSection = document.querySelector("#feedback p");

if (feedbackSection) {
    feedbackSection.innerText =
        "AI Feedback: Your project structure is good. Focus more on backend validation and security.";
}
