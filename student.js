const projectList = document.getElementById("projectList");
const studentId = sessionStorage.getItem("user_id");

// fetch available projects
async function loadProjects() {
    try {
        const response = await fetch("http://127.0.0.1:5000/student/projects");
        const projects = await response.json();

        projectList.innerHTML = "";

        if (projects.length === 0) {
            projectList.innerHTML = "<p>No projects available.</p>";
            return;
        }

        projects.forEach(project => {
            const div = document.createElement("div");
            div.className = "project-card";

            div.innerHTML = `
                <h3>${project[1]}</h3>
                <p><strong>Domain:</strong> ${project[2]}</p>
                <p>${project[3]}</p>
                <button onclick="selectProject(${project[0]})">
                    Select Project
                </button>
            `;

            projectList.appendChild(div);
        });

    } catch (err) {
        projectList.innerHTML = "Failed to load projects";
        console.error(err);
    }
}

loadProjects();


// select project
async function selectProject(projectId) {
    if (!studentId) {
        alert("User not logged in");
        return;
    }

    const confirmSelect = confirm("Once selected, project cannot be changed. Continue?");
    if (!confirmSelect) return;

    try {
        const response = await fetch(
            "http://127.0.0.1:5000/student/select-project",
            {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    project_id: projectId,
                    student_id: studentId
                })
            }
        );

        const result = await response.json();

        if (result.success) {
            alert("Project selected successfully!");
            loadProjects(); // refresh list
        } else {
            alert("Project selection failed");
        }
    } catch (err) {
        alert("Server error");
        console.error(err);
    }
}
