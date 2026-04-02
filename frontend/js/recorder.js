let mediaRecorder;
let audioChunks = [];
let isRecording = false;

// Wait for DOM to load
window.addEventListener('DOMContentLoaded', () => {
    const recordBtn = document.getElementById("recordBtn");
    const recordStatus = document.getElementById("recordStatus");

    if (!recordBtn) return; // Not on record page

    recordBtn.onclick = async () => {
        if (!isRecording) {
            // Start recording
            try {
                const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

                mediaRecorder = new MediaRecorder(stream);
                audioChunks = [];

                mediaRecorder.ondataavailable = e => {
                    audioChunks.push(e.data);
                };

                mediaRecorder.onstop = async () => {
                    recordStatus.innerText = "Processing...";
                    recordBtn.disabled = true;

                    const blob = new Blob(audioChunks, { type: 'audio/webm' });

                    const formData = new FormData();
                    formData.append("audio", blob, "recording.webm");

                    try {
                        const res = await fetch("http://127.0.0.1:5000/transcribe", {
                            method: "POST",
                            body: formData
                        });

                        const data = await res.json();

                        if (data.error) throw new Error(data.error);

                        localStorage.setItem("raw", data.raw || data.text);
                        localStorage.setItem("refined", data.refined || data.text);

                        window.location.href = "transcription.html";
                    } catch (e) {
                        alert("Error: " + e.message);
                        recordStatus.innerText = "Idle";
                        recordBtn.disabled = false;
                        recordBtn.innerText = "🎤 Start Recording";
                        isRecording = false;
                    }
                };

                mediaRecorder.start();
                isRecording = true;
                recordStatus.innerText = "🔴 Recording... Click to stop";
                recordBtn.innerText = "⏹️ Stop Recording";

            } catch (err) {
                alert("Microphone Error: " + err.message);
                recordStatus.innerText = "Error accessing microphone";
            }

        } else {
            // Stop recording
            mediaRecorder.stop();
            mediaRecorder.stream.getTracks().forEach(track => track.stop());
            isRecording = false;
        }
    };
});
