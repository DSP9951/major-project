const API_URL = "http://127.0.0.1:5000";

// --- RECORD PAGE LOGIC ---
async function sendAudio() {
    const fileInput = document.getElementById("audioFile");
    if (!fileInput.files.length) return alert("Please select a file!");

    const file = fileInput.files[0];
    const fd = new FormData();
    fd.append("audio", file);

    const btn = document.querySelector("button");
    btn.innerText = "Processing...";
    btn.disabled = true;

    try {
        const res = await fetch(`${API_URL}/transcribe`, { method: "POST", body: fd });
        const data = await res.json();

        if (data.error) throw new Error(data.error);

        localStorage.setItem("raw", data.raw || data.text);
        localStorage.setItem("refined", data.refined || data.text);

        window.location.href = "transcription.html";
    } catch (e) {
        alert("Error: " + e.message);
        btn.innerText = "Transcribe";
        btn.disabled = false;
    }
}

// --- TRANSCRIPTION PAGE LOGIC ---
function loadTranscription() {
    if (document.getElementById("rawText"))
        document.getElementById("rawText").innerText = localStorage.getItem("raw") || "No transcription found.";
}

// --- CORRECTION PAGE LOGIC ---
function loadCorrection() {
    if (document.getElementById("refinedText"))
        document.getElementById("refinedText").innerText = localStorage.getItem("refined") || "No refined text found.";
}

// --- TRANSLATE PAGE LOGIC ---
// Implemented directly in translate.html to handle specific UI elements like the loader

// --- DIAGNOSTICS PAGE LOGIC ---
async function checkHealth() {
    const output = document.getElementById("health");
    output.innerText = "Running diagnostics...";

    try {
        const res = await fetch(`${API_URL}/health`);
        const data = await res.json();
        output.innerText = JSON.stringify(data, null, 2);
    } catch (e) {
        output.innerText = "Error connecting to backend: " + e.message;
    }
}

// Auto-load logic based on page
window.onload = () => {
    if (document.getElementById("rawText")) loadTranscription();
    if (document.getElementById("refinedText")) loadCorrection();
};
