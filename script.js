let session_id = localStorage.getItem("session_id");

if (session_id) {
  showChat();
}

function showChat() {
  document.getElementById("loginBox").classList.add("hidden");
  document.getElementById("chatUI").classList.remove("hidden");
}

async function login() {
  const u = document.getElementById("user").value.trim();
  const p = document.getElementById("pass").value.trim();

  if (!u || !p) {
    alert("املأ جميع الحقول");
    return;
  }

  const res = await fetch("/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username: u, password: p })
  });

  const data = await res.json();

  if (data.success) {
    session_id = data.session_id;
    localStorage.setItem("session_id", session_id);
    showChat();
  } else {
    alert("❌ اسم المستخدم أو كلمة المرور خطأ");
  }
}

function logout() {
  localStorage.clear();
  location.reload();
}

function addMsg(text, type) {
  const chat = document.getElementById("chat");
  const div = document.createElement("div");
  div.className = `msg ${type}`;
  div.textContent = text;
  chat.appendChild(div);
  scrollToBottom();
}

function scrollToBottom() {
  const chat = document.getElementById("chat");
  chat.scrollTop = chat.scrollHeight;
}

function showTyping() {
  document.getElementById("typingIndicator").classList.remove("hidden");
  scrollToBottom();
}

function hideTyping() {
  document.getElementById("typingIndicator").classList.add("hidden");
}

async function send() {
  const input = document.getElementById("msg");
  const text = input.value.trim();
  if (!text) return;

  addMsg(text, "user");
  input.value = "";
  
  showTyping();

  try {
    const res = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text, session_id })
    });

    const data = await res.json();
    
    hideTyping();

    const reply = data.reply || data.error || "حدث خطأ ما";
    addMsg(reply, "bot");
    
  } catch (error) {
    hideTyping();
    addMsg("❌ تعذر الاتصال بالسيرفر", "bot");
  }
}