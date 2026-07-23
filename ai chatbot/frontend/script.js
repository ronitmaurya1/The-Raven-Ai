// script.js
// ---------
// Handles: sending messages, streaming AI responses, rendering markdown
// + code highlighting, localStorage chat history, copy button, auto
// scroll, Enter/Shift+Enter, loading indicator, error handling.

const chatWindow = document.getElementById("chatWindow");
const chatForm = document.getElementById("chatForm");
const userInput = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const loadingIndicator = document.getElementById("loadingIndicator");
const clearBtn = document.getElementById("clearBtn");

const STORAGE_KEY = "ai_chatbot_history";

// In-memory copy of the conversation. Also persisted to localStorage.
let messages = JSON.parse(localStorage.getItem(STORAGE_KEY) || "[]");

// ---------- Render helpers ----------

function renderMessage(role, content) {
  const wrapper = document.createElement("div");
  wrapper.className = `message ${role}`;

  const avatar = document.createElement("div");
  avatar.className = "avatar";
  avatar.textContent = role === "user" ? "🐺" : "🐉";

  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.innerHTML = marked.parse(content || "");

  wrapper.appendChild(avatar);
  wrapper.appendChild(bubble);

  // Copy button + syntax highlighting only for assistant messages
  if (role === "assistant") {
    bubble.querySelectorAll("pre code").forEach((block) => hljs.highlightElement(block));

    const copyBtn = document.createElement("button");
    copyBtn.className = "copy-btn";
    copyBtn.textContent = "📋 Copy";
    copyBtn.onclick = () => {
      navigator.clipboard.writeText(content);
      copyBtn.textContent = "✅ Copied";
      setTimeout(() => (copyBtn.textContent = "📋 Copy"), 1500);
    };
    bubble.appendChild(copyBtn);
  }

  chatWindow.appendChild(wrapper);
  scrollToBottom();
  return bubble;
}

function scrollToBottom() {
  chatWindow.scrollTop = chatWindow.scrollHeight;
}

function saveHistory() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(messages));
}

function loadHistory() {
  chatWindow.innerHTML = "";
  messages.forEach((m) => renderMessage(m.role, m.content));
}

// ---------- Auto-resize textarea ----------
userInput.addEventListener("input", () => {
  userInput.style.height = "auto";
  userInput.style.height = Math.min(userInput.scrollHeight, 200) + "px";
});

// ---------- Enter to send, Shift+Enter for newline ----------
userInput.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    chatForm.requestSubmit();
  }
});

// ---------- Clear chat ----------
clearBtn.addEventListener("click", () => {
  if (!confirm("Clear entire chat history?")) return;
  messages = [];
  saveHistory();
  chatWindow.innerHTML = "";
});

// ---------- Send message + stream response ----------
chatForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const text = userInput.value.trim();
  if (!text) return;

  // Add user message
  messages.push({ role: "user", content: text });
  renderMessage("user", text);
  saveHistory();

  userInput.value = "";
  userInput.style.height = "auto";
  sendBtn.disabled = true;
  loadingIndicator.classList.remove("hidden");
  scrollToBottom();

  // Placeholder bubble for the streaming assistant reply
  let assistantText = "";
  let bubble = null;

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages }),
    });

    if (!response.ok || !response.body) {
      throw new Error(`Server error: ${response.status}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    loadingIndicator.classList.add("hidden");
    bubble = renderMessage("assistant", "");

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n\n");
      buffer = lines.pop(); // keep incomplete chunk for next read

      for (const line of lines) {
        if (!line.startsWith("data: ")) continue;
        const data = line.slice(6).trim();

        if (data === "[DONE]") continue;

        try {
          const parsed = JSON.parse(data);
          if (parsed.error) {
            throw new Error(parsed.error);
          }
          assistantText += parsed.content || "";
          bubble.innerHTML = marked.parse(assistantText);
          bubble.querySelectorAll("pre code").forEach((b) => hljs.highlightElement(b));
          scrollToBottom();
        } catch (err) {
          // If it's a JSON parse error on a partial chunk, ignore silently.
          if (err.message && !err.message.includes("JSON")) {
            throw err;
          }
        }
      }
    }

    // Save final assistant message to history
    messages.push({ role: "assistant", content: assistantText });
    saveHistory();

    // Re-render bubble fully (adds copy button + final highlighting)
    bubble.parentElement.remove();
    renderMessage("assistant", assistantText);
  } catch (err) {
    loadingIndicator.classList.add("hidden");
    if (bubble) bubble.parentElement.remove();
    renderMessage("assistant", `⚠️ **Error:** ${err.message || "Something went wrong. Please try again."}`);
  } finally {
    sendBtn.disabled = false;
  }
});

// ---------- Init ----------
loadHistory();
