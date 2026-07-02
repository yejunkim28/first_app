const messagesEl = document.getElementById("messages");
const formEl = document.getElementById("chat-form");
const inputEl = document.getElementById("chat-input");
const todoListEl = document.getElementById("todo-list");
const eventListEl = document.getElementById("event-list");

let history = [];

function addBubble(role, text) {
  const msg = document.createElement("div");
  msg.className = `msg ${role}`;
  const bubble = document.createElement("div");
  bubble.className = "bubble";
  bubble.textContent = text;
  msg.appendChild(bubble);
  messagesEl.appendChild(msg);
}

function addToolChip(name) {
  const chip = document.createElement("div");
  chip.className = "tool-chip";
  chip.textContent = `using ${name}...`;
  messagesEl.appendChild(chip);
}

function renderNewMessages(fromIndex, msgs) {
  for (let i = fromIndex; i < msgs.length; i++) {
    const m = msgs[i];
    if (typeof m.content === "string") {
      if (m.role === "user") addBubble("user", m.content);
      continue;
    }
    if (!Array.isArray(m.content)) continue;
    for (const block of m.content) {
      if (block.type === "text" && block.text.trim()) {
        addBubble(m.role, block.text);
      } else if (block.type === "tool_use") {
        addToolChip(block.name);
      }
    }
  }
  messagesEl.scrollTop = messagesEl.scrollHeight;
}

function setBusy(busy) {
  inputEl.disabled = busy;
  formEl.querySelector("button").disabled = busy;
}

async function sendMessage(text) {
  history.push({ role: "user", content: text });
  addBubble("user", text);
  messagesEl.scrollTop = messagesEl.scrollHeight;
  setBusy(true);

  const beforeLength = history.length;
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messages: history }),
    });
    const data = await res.json();
    history = data.messages;
    renderNewMessages(beforeLength, history);
  } catch (err) {
    addBubble("assistant", "Something went wrong talking to the backend.");
    console.error(err);
  } finally {
    setBusy(false);
    refreshSidebar();
  }
}

formEl.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = inputEl.value.trim();
  if (!text) return;
  inputEl.value = "";
  sendMessage(text);
});

async function refreshSidebar() {
  try {
    const [todos, events] = await Promise.all([
      fetch("/api/todos").then((r) => r.json()),
      fetch("/api/events").then((r) => r.json()),
    ]);
    renderTodos(todos);
    renderEvents(events);
  } catch (err) {
    console.error(err);
  }
}

function renderTodos(todos) {
  todoListEl.innerHTML = "";
  if (todos.length === 0) {
    const li = document.createElement("li");
    li.className = "empty";
    li.textContent = "Nothing yet.";
    todoListEl.appendChild(li);
    return;
  }
  for (const t of todos) {
    const li = document.createElement("li");
    if (t.done) li.className = "done";
    li.textContent = t.text;
    todoListEl.appendChild(li);
  }
}

function renderEvents(events) {
  eventListEl.innerHTML = "";
  if (events.length === 0) {
    const li = document.createElement("li");
    li.className = "empty";
    li.textContent = "Nothing scheduled.";
    eventListEl.appendChild(li);
    return;
  }
  for (const e of events) {
    const li = document.createElement("li");
    const when = document.createElement("span");
    when.className = "event-when";
    when.textContent = e.when_text;
    li.appendChild(when);
    li.appendChild(document.createTextNode(" " + e.title));
    eventListEl.appendChild(li);
  }
}

refreshSidebar();
