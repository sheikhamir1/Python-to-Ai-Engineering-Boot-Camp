import { api, tokenStore } from "./api.js";
import {
  el,
  toast,
  renderMarkdown,
  formatDate,
  formatTime,
  getInitials,
} from "./ui.js";

const state = {
  user: null,
  conversations: [],
  currentConvId: null,
  messages: [],
  loading: false,
};

export async function init() {
  if (!tokenStore.get()) {
    showAuthPage();
    return;
  }

  try {
    state.user = await api.me();
    state.conversations = (await api.listConversations()).items;
    state.conversations.sort(
      (a, b) => new Date(b.updated_at) - new Date(a.updated_at),
    );
    showChatPage();
  } catch (err) {
    tokenStore.clear();
    showAuthPage();
  }
}

function showAuthPage() {
  const app = document.getElementById("app");
  app.innerHTML = "";

  let isLogin = true;

  const errorDiv = el("div", { className: "error-msg", id: "auth-error" });
  const emailInput = el("input", {
    type: "email",
    id: "email",
    placeholder: "you@example.com",
  });
  const passwordInput = el("input", {
    type: "password",
    id: "password",
    placeholder: "Password (min 8 chars)",
  });

  const submitBtn = el("button", { id: "submit" }, ["Sign In"]);
  submitBtn.onclick = async () => {
    const email = emailInput.value.trim();
    const password = passwordInput.value;

    if (!email || !password) {
      errorDiv.textContent = "Please fill all fields";
      errorDiv.classList.add("show");
      return;
    }

    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="spinner"></span> Please wait...';
    errorDiv.classList.remove("show");

    try {
      const res = isLogin
        ? await api.login(email, password)
        : await api.register(email, password);

      tokenStore.set(res.access_token);
      state.user = res.user;
      const convRes = await api.listConversations();
      state.conversations = convRes.items.sort(
        (a, b) => new Date(b.updated_at) - new Date(a.updated_at),
      );
      showChatPage();
      toast("Welcome " + state.user.email, "success");
    } catch (err) {
      errorDiv.textContent = err.message || "Authentication failed";
      errorDiv.classList.add("show");
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = isLogin ? "Sign In" : "Sign Up";
    }
  };

  const toggleLink = el(
    "a",
    {
      onClick: () => {
        isLogin = !isLogin;
        document.getElementById("title").textContent = isLogin
          ? "Welcome Back"
          : "Create Account";
        submitBtn.textContent = isLogin ? "Sign In" : "Sign Up";
        toggleLink.textContent = isLogin ? "Create account" : "Sign in instead";
        errorDiv.classList.remove("show");
      },
    },
    [isLogin ? "Create account" : "Sign in instead"],
  );

  const card = el("div", { className: "auth-card" }, [
    el("h1", { id: "title" }, ["Welcome Back"]),
    el("p", {}, ["Sign in to continue"]),
    errorDiv,
    el("label", {}, ["Email"]),
    emailInput,
    el("label", {}, ["Password"]),
    passwordInput,
    submitBtn,
    el("div", { className: "auth-toggle" }, [
      "Don't have an account? ",
      toggleLink,
    ]),
  ]);

  app.appendChild(el("div", { className: "auth-page" }, [card]));
}

function showChatPage() {
  const app = document.getElementById("app");
  app.innerHTML = "";

  const container = el("div", { className: "chat-container" }, [
    renderSidebar(),
    renderMainArea(),
  ]);

  app.appendChild(container);
  updateHeader();
}

function renderSidebar() {
  const newChatBtn = el(
    "button",
    {
      onClick: async () => {
        try {
          const conv = await api.createConversation(null);
          state.conversations.unshift(conv);
          state.currentConvId = conv.id;
          state.messages = [];
          updateSidebar();
          updateMainArea();
          updateHeader();
          document.getElementById("message-input")?.focus();
        } catch (err) {
          toast(err.message, "error");
        }
      },
    },
    ["+ New Chat"],
  );

  const conversationsList = el("div", {
    className: "conversations-list",
    id: "conv-list",
  });
  renderConversationsList(conversationsList);

  // User profile
  const userAvatar = el("div", { className: "user-avatar" }, [
    getInitials(state.user.email),
  ]);
  const userEmail = el("div", { className: "user-email" }, [state.user.email]);
  const userStatus = el("div", { className: "user-status" }, ["Online"]);
  const userProfile = el("div", { className: "user-profile" }, [
    userAvatar,
    el("div", { className: "user-details" }, [userEmail, userStatus]),
  ]);

  const logoutBtn = el(
    "button",
    {
      onClick: async () => {
        if (confirm("Are you sure you want to sign out?")) {
          try {
            await api.logout();
          } catch (err) {
            console.error(err);
          }
          tokenStore.clear();
          state.user = null;
          state.conversations = [];
          state.currentConvId = null;
          state.messages = [];
          showAuthPage();
          toast("Signed out successfully", "info");
        }
      },
    },
    ["Sign Out"],
  );

  return el("div", { className: "sidebar", id: "sidebar" }, [
    el("div", { className: "sidebar-header" }, [newChatBtn]),
    conversationsList,
    el("div", { className: "sidebar-footer" }, [userProfile, logoutBtn]),
  ]);
}

function renderConversationsList(container) {
  container.innerHTML = "";

  if (state.conversations.length === 0) {
    container.appendChild(
      el(
        "p",
        {
          style:
            "color: #95a5a6; padding: 20px; text-align: center; font-size: 13px;",
        },
        ["No conversations yet. Click '+ New Chat' to start."],
      ),
    );
    return;
  }

  // Group conversations by date
  const grouped = {};
  state.conversations.forEach((conv) => {
    const group = formatDate(conv.updated_at);
    if (!grouped[group]) grouped[group] = [];
    grouped[group].push(conv);
  });

  ["Today", "Yesterday", "This Week", "This Month", "Earlier"].forEach(
    (group) => {
      const convs = grouped[group];
      if (!convs || convs.length === 0) return;

      const groupDiv = el("div", { className: "conversation-group" }, [
        el("h3", {}, [group]),
        ...convs.map((conv) => {
          const deleteBtn = el(
            "span",
            {
              className: "conversation-delete",
              onClick: async (e) => {
                e.stopPropagation();
                if (
                  confirm("Delete this conversation? This cannot be undone.")
                ) {
                  try {
                    await api.deleteConversation(conv.id);
                    state.conversations = state.conversations.filter(
                      (c) => c.id !== conv.id,
                    );
                    if (state.currentConvId === conv.id) {
                      state.currentConvId = null;
                      state.messages = [];
                      updateMainArea();
                      updateHeader();
                    }
                    renderConversationsList(container);
                    toast("Conversation deleted", "success");
                  } catch (err) {
                    toast(err.message, "error");
                  }
                }
              },
            },
            ["×"],
          );

          const info = el("div", { className: "conversation-info" }, [
            el("div", { className: "conversation-title" }, [
              conv.title || "New Chat",
            ]),
            el("div", { className: "conversation-time" }, [
              formatTime(conv.updated_at),
            ]),
          ]);

          return el(
            "div",
            {
              className: `conversation-item ${conv.id === state.currentConvId ? "active" : ""}`,
              onClick: () => loadConversation(conv.id),
            },
            [info, deleteBtn],
          );
        }),
      ]);

      container.appendChild(groupDiv);
    },
  );
}

function updateSidebar() {
  const list = document.getElementById("conv-list");
  if (list) renderConversationsList(list);
}

function renderMainArea() {
  const renameBtn = el(
    "button",
    {
      onClick: handleRename,
    },
    ["Rename"],
  );

  const deleteBtn = el(
    "button",
    {
      className: "delete-btn",
      onClick: handleDelete,
    },
    ["Delete"],
  );

  const mobileMenuBtn = el(
    "button",
    {
      className: "mobile-menu-btn",
      onClick: () => {
        const sidebar = document.getElementById("sidebar");
        sidebar.classList.toggle("open");
      },
    },
    ["☰"],
  );

  const header = el("div", { className: "chat-header", id: "chat-header" }, [
    el("div", { style: "display: flex; align-items: center; gap: 10px;" }, [
      mobileMenuBtn,
      el("div", { className: "chat-header-info" }, [
        el("h2", { id: "chat-title" }, ["AI Assistant"]),
        el("p", { id: "chat-subtitle" }, ["Start a new conversation"]),
      ]),
    ]),
    el("div", { className: "chat-actions", id: "chat-actions" }),
  ]);

  const messagesArea = el(
    "div",
    {
      className: "messages-area",
      id: "messages-area",
    },
    [
      el(
        "div",
        {
          className: "messages-container",
          id: "messages-container",
        },
        [renderMessages()],
      ),
    ],
  );

  const inputError = el("div", { className: "input-error", id: "input-error" });

  const textarea = el("textarea", {
    id: "message-input",
    rows: "1",
    placeholder: "Type your message... (Shift+Enter for new line)",
    onInput: autoResizeTextarea,
    onKeydown: (e) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        sendMessage();
      }
    },
  });

  const sendBtn = el("button", { id: "send-btn", onClick: sendMessage }, [
    "Send",
  ]);

  const inputArea = el("div", { className: "input-area" }, [
    el("div", { className: "input-container" }, [textarea, sendBtn]),
    inputError,
  ]);

  return el("div", { className: "main-content" }, [
    header,
    messagesArea,
    inputArea,
  ]);
}

function autoResizeTextarea(e) {
  const textarea = e.target;
  textarea.style.height = "auto";
  textarea.style.height = Math.min(textarea.scrollHeight, 150) + "px";
}

function updateHeader() {
  const title = document.getElementById("chat-title");
  const subtitle = document.getElementById("chat-subtitle");
  const actions = document.getElementById("chat-actions");

  if (!title || !subtitle || !actions) return;

  if (state.currentConvId) {
    const conv = state.conversations.find((c) => c.id === state.currentConvId);
    title.textContent = conv?.title || "New Chat";
    subtitle.textContent = `${state.messages.length} message${state.messages.length !== 1 ? "s" : ""} • ${formatTime(conv?.updated_at)}`;

    actions.innerHTML = "";
    actions.appendChild(el("button", { onClick: handleRename }, ["Rename"]));
    actions.appendChild(
      el("button", { className: "delete-btn", onClick: handleDelete }, [
        "Delete",
      ]),
    );
  } else {
    title.textContent = "AI Assistant";
    subtitle.textContent = "Select a conversation or start a new one";
    actions.innerHTML = "";
  }
}

function updateMainArea() {
  const container = document.getElementById("messages-container");
  if (container) {
    container.innerHTML = "";
    container.appendChild(renderMessages());
  }
  updateHeader();
}

function renderMessages() {
  if (!state.currentConvId || state.messages.length === 0) {
    return el("div", { className: "empty-state" }, [
      el("div", { className: "empty-state-icon" }, ["💬"]),
      el("h2", {}, ["How can I help you today?"]),
      el("p", {}, [
        "Type a message below to start a new conversation, or select an existing one from the sidebar.",
      ]),
    ]);
  }

  return el(
    "div",
    {},
    state.messages.map((msg) => renderMessage(msg)),
  );
}

function renderMessage(msg) {
  const bubble = el("div", { className: "message-bubble" });

  if (msg.role === "user") {
    bubble.textContent = msg.content;
  } else {
    bubble.innerHTML = renderMarkdown(msg.content);
  }

  // Add metadata (timestamp + model)
  const meta = el("div", { className: "message-meta" });

  if (msg.role === "assistant" && msg.model) {
    meta.appendChild(el("span", { className: "message-model" }, [msg.model]));
  }

  if (msg.created_at) {
    meta.appendChild(el("span", {}, [formatTime(msg.created_at)]));
  }

  bubble.appendChild(meta);

  return el("div", { className: `message ${msg.role}` }, [bubble]);
}

async function loadConversation(id) {
  state.currentConvId = id;
  state.messages = [];
  updateMainArea();
  updateSidebar();

  try {
    const msgs = await api.listMessages(id);
    state.messages = msgs.items;
    updateMainArea();
    scrollToBottom();
  } catch (err) {
    toast(err.message || "Failed to load conversation", "error");
  }
}

async function handleRename() {
  if (!state.currentConvId) return;

  const conv = state.conversations.find((c) => c.id === state.currentConvId);
  const currentTitle = conv?.title || "New Chat";
  const newTitle = prompt("Enter new conversation title:", currentTitle);

  if (!newTitle || newTitle.trim() === currentTitle) return;

  try {
    const updated = await api.renameConversation(
      state.currentConvId,
      newTitle.trim(),
    );
    // Update in state
    const index = state.conversations.findIndex(
      (c) => c.id === state.currentConvId,
    );
    if (index !== -1) {
      state.conversations[index] = updated;
    }
    updateHeader();
    updateSidebar();
    toast("Conversation renamed", "success");
  } catch (err) {
    toast(err.message || "Failed to rename", "error");
  }
}

async function handleDelete() {
  if (!state.currentConvId) return;
  if (!confirm("Delete this conversation? This cannot be undone.")) return;

  try {
    await api.deleteConversation(state.currentConvId);
    state.conversations = state.conversations.filter(
      (c) => c.id !== state.currentConvId,
    );
    state.currentConvId = null;
    state.messages = [];
    updateMainArea();
    updateSidebar();
    toast("Conversation deleted", "success");
  } catch (err) {
    toast(err.message || "Failed to delete", "error");
  }
}

async function sendMessage() {
  const input = document.getElementById("message-input");
  const sendBtn = document.getElementById("send-btn");
  const errorDiv = document.getElementById("input-error");

  const content = input.value.trim();
  if (!content || state.loading) return;

  errorDiv.classList.remove("show");

  // Create conversation if none exists
  if (!state.currentConvId) {
    try {
      const conv = await api.createConversation(null);
      state.conversations.unshift(conv);
      state.currentConvId = conv.id;
      updateSidebar();
    } catch (err) {
      errorDiv.textContent = err.message || "Failed to create conversation";
      errorDiv.classList.add("show");
      return;
    }
  }

  state.loading = true;
  input.disabled = true;
  sendBtn.disabled = true;
  sendBtn.innerHTML = '<span class="spinner"></span>';

  const userMsg = {
    role: "user",
    content,
    created_at: new Date().toISOString(),
    id: Date.now().toString(),
  };
  state.messages.push(userMsg);
  input.value = "";
  input.style.height = "auto";
  updateMainArea();

  // Add typing indicator
  const container = document.getElementById("messages-container");
  const typingDiv = el(
    "div",
    { className: "message assistant", id: "typing-msg" },
    [
      el("div", { className: "message-bubble" }, [
        el("div", { className: "typing-indicator" }, [
          el("span", { className: "typing-dot" }),
          el("span", { className: "typing-dot" }),
          el("span", { className: "typing-dot" }),
        ]),
      ]),
    ],
  );
  container.appendChild(typingDiv);
  scrollToBottom();

  try {
    const res = await api.sendMessage(state.currentConvId, content);

    // Remove optimistic user message and add real ones
    state.messages = state.messages.filter((m) => m.id !== userMsg.id);
    state.messages.push(res.user_message, res.assistant_message);

    document.getElementById("typing-msg")?.remove();
    updateMainArea();
    scrollToBottom();

    // Refresh conversation list (title might have changed)
    const convRes = await api.listConversations();
    state.conversations = convRes.items.sort(
      (a, b) => new Date(b.updated_at) - new Date(a.updated_at),
    );
    updateSidebar();
    updateHeader();
  } catch (err) {
    state.messages = state.messages.filter((m) => m.id !== userMsg.id);
    document.getElementById("typing-msg")?.remove();
    errorDiv.textContent = err.message || "Failed to send message";
    errorDiv.classList.add("show");
    input.value = content;
    autoResizeTextarea({ target: input });
    updateMainArea();
  } finally {
    state.loading = false;
    input.disabled = false;
    sendBtn.disabled = false;
    sendBtn.textContent = "Send";
    input.focus();
  }
}

function scrollToBottom() {
  const area = document.getElementById("messages-area");
  if (area) {
    setTimeout(() => {
      area.scrollTop = area.scrollHeight;
    }, 50);
  }
}
