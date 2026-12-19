const form = document.querySelector("#upload");
const heading = document.querySelector("#heading");
const input = document.querySelector("#photo");
const preview = document.querySelector("#preview");
const results = document.querySelector("#results");
const error = document.querySelector("#error");
const choose = document.querySelector("#choose");
const send = document.querySelector("#send");

let selectedFile = null;

function selectPhoto(file) {
    if (!file || send.disabled) {
        return;
    }

    error.textContent = "";
    results.replaceChildren();
    heading.textContent = "Загрузите фотографию";
    selectedFile = null;

    if (preview.src) {
        URL.revokeObjectURL(preview.src);
        preview.removeAttribute("src");
    }
    preview.hidden = true;

    const formats = ["image/jpeg", "image/png", "image/webp"];
    if (!formats.includes(file.type)) {
        error.textContent = "Выберите JPEG, PNG или WebP.";
        return;
    }

    if (file.size > 10 * 1024 * 1024) {
        error.textContent = "Выберите файл размером до 10 МБ.";
        return;
    }

    selectedFile = file;
    preview.src = URL.createObjectURL(file);
    preview.hidden = false;
}

function showResults(predictions) {
    heading.textContent = "Результат распознавания";
    results.replaceChildren();

    for (const prediction of predictions) {
        const row = document.createElement("div");
        row.className = "result";

        const label = document.createElement("span");
        label.textContent = prediction.label;

        const score = document.createElement("strong");
        const percent = prediction.confidence.toFixed(2).replace(".", ",");
        score.textContent = percent + " %";

        row.append(label, score);
        results.append(row);
    }

    const meter = document.createElement("div");
    meter.className = "meter";
    const fill = document.createElement("div");
    fill.style.width = predictions[0].confidence + "%";
    meter.append(fill);
    results.firstElementChild.after(meter);
}

async function recognize(event) {
    event.preventDefault();
    if (send.disabled) {
        return;
    }
    if (!selectedFile) {
        input.click();
        return;
    }

    const data = new FormData();
    data.append("file", selectedFile);
    error.textContent = "";
    choose.disabled = true;
    send.disabled = true;
    form.setAttribute("aria-busy", "true");

    try {
        const response = await fetch("/api/predict", {
            method: "POST",
            body: data
        });
        const answer = await response.json();
        if (!response.ok) {
            error.textContent = answer.detail;
            return;
        }
        showResults(answer.results);
    } catch {
        error.textContent = "Не удалось получить результат. Попробуйте ещё раз.";
    } finally {
        choose.disabled = false;
        send.disabled = false;
        form.removeAttribute("aria-busy");
    }
}

choose.addEventListener("click", () => {
    input.click();
});

input.addEventListener("change", () => {
    selectPhoto(input.files[0]);
    input.value = "";
});

preview.addEventListener("error", () => {
    preview.hidden = true;
    selectedFile = null;
    error.textContent = "Фотография не открывается. Выберите другой файл.";
});

form.addEventListener("click", (event) => {
    if (event.target === form && !send.disabled) {
        input.click();
    }
});

form.addEventListener("dragover", (event) => {
    event.preventDefault();
    form.classList.add("dragging");
});

form.addEventListener("dragleave", () => {
    form.classList.remove("dragging");
});

form.addEventListener("drop", (event) => {
    event.preventDefault();
    form.classList.remove("dragging");
    selectPhoto(event.dataTransfer.files[0]);
});

form.addEventListener("submit", recognize);
