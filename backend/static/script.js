async function addTask() {
    const data = {
        title: document.getElementById("title").value,
        description: document.getElementById("description").value,
        difficulty: Number(document.getElementById("difficulty").value),
        duration: Number(document.getElementById("duration").value),
        urgency: Number(document.getElementById("urgency").value),
        importance: Number(document.getElementById("importance").value),
    };

    const response = await fetch("http://127.0.0.1:8000/api/tasks/", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(data)
    });

    loadTasks();
}

async function loadTasks() {
    const response = await fetch("http://127.0.0.1:8000/api/tasks/");
    const tasks = await response.json();

    const container = document.getElementById("task-list");
    container.innerHTML = "";

    tasks.forEach(task => {
        container.innerHTML += `
            <div class="task-box">
                <b>${task.title}</b><br>
                Score: ${task.score}<br>
                Duration: ${task.duration} mins
            </div>
        `;
    });
}

loadTasks();
