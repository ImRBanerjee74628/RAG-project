// Local testing ke liye localhost URL (Day 6 mein ise Render URL se replace karenge)
const API_BASE_URL = "https://rag-project-m3s1.onrender.com";

const pdfInput = document.getElementById("pdfInput");
const uploadBtn = document.getElementById("uploadBtn");
const uploadStatus = document.getElementById("uploadStatus");
const chatBox = document.getElementById("chatBox");
const chatForm = document.getElementById("chatForm");
const questionInput = document.getElementById("questionInput");
const askBtn = document.getElementById("askBtn");

// 1. PDF Upload Handler
uploadBtn.addEventListener("click", async () => {
  const file = pdfInput.files[0];
  if (!file) {
    setStatus("At first select any PDF.", true);
    return;
  }

  const formData = new FormData();
  formData.append("file", file);

  uploadBtn.disabled = true;
  setStatus("PDF is processing and indexing...", false);

  try {
    const response = await fetch(`${API_BASE_URL}/upload`, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Upload failed.");
    }

    setStatus(`✅ ${data.message} (${data.chunks_indexed} chunks indexed)`, false);
  } catch (error) {
    setStatus(`❌ Error: ${error.message}`, true);
  } finally {
    uploadBtn.disabled = false;
  }
});

// 2. Question Ask Handler
chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const question = questionInput.value.trim();
  if (!question) return;

  addMessage(question, "user");
  questionInput.value = "";
  askBtn.disabled = true;

  const loadingMsg = addMessage("Thinking...", "bot");

  try {
    const response = await fetch(`${API_BASE_URL}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Answer cannot be generated.");
    }


    loadingMsg.remove();
    addMessage(data.answer, "bot", data.sources);
  } catch (error) {
    loadingMsg.textContent = `❌ Error: ${error.message}`;
  } finally {
    askBtn.disabled = false;
  }
});

function setStatus(text, isError) {
  uploadStatus.textContent = text;
  uploadStatus.className = isError ? "status-msg error" : "status-msg";
}

function addMessage(text, sender, sources = []) {
  const msgDiv = document.createElement("div");
  msgDiv.className = `message ${sender}`;

  const textP = document.createElement("p");
  textP.textContent = text;
  msgDiv.appendChild(textP);


  if (sources && sources.length > 0) {
    const sourcesDiv = document.createElement("div");
    sourcesDiv.className = "sources";
    sourcesDiv.innerHTML = "<strong>Sources:</strong><br/>";

    sources.forEach((src) => {
      const badge = document.createElement("span");
      badge.className = "source-badge";
      badge.title = src.snippet; 
      badge.textContent = `${src.file} (Page ${src.page})`;
      sourcesDiv.appendChild(badge);
    });

    msgDiv.appendChild(sourcesDiv);
  }

  chatBox.appendChild(msgDiv);
  chatBox.scrollTop = chatBox.scrollHeight;
  return msgDiv;
}