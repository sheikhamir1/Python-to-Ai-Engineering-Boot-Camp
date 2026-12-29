const TOKEN_KEY = "chatbot_token";

export const tokenStore = {
  get: () => localStorage.getItem(TOKEN_KEY),
  set: (token) => localStorage.setItem(TOKEN_KEY, token),
  clear: () => localStorage.removeItem(TOKEN_KEY),
};

async function request(path, options = {}) {
  const { method = "GET", body, auth = true } = options;

  const headers = { "Content-Type": "application/json" };
  if (auth && tokenStore.get()) {
    headers["Authorization"] = `Bearer ${tokenStore.get()}`;
  }

  const res = await fetch(`/api/v1${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  if (res.status === 204) return null;

  const data = await res.json().catch(() => null);

  if (!res.ok) {
    const error = new Error(data?.detail || "Request failed");
    error.status = res.status;
    if (res.status === 401) tokenStore.clear();
    throw error;
  }

  return data;
}

export const api = {
  register: (email, password) =>
    request("/auth/register", {
      method: "POST",
      body: { email, password },
      auth: false,
    }),

  login: (email, password) =>
    request("/auth/login", {
      method: "POST",
      body: { email, password },
      auth: false,
    }),

  me: () => request("/auth/me"),

  logout: () => request("/auth/logout", { method: "POST" }),

  listConversations: () => request("/conversations"),

  createConversation: (title = null) =>
    request("/conversations", { method: "POST", body: { title } }),

  getConversation: (id) => request(`/conversations/${id}`),

  renameConversation: (id, title) =>
    request(`/conversations/${id}`, { method: "PATCH", body: { title } }),

  deleteConversation: (id) =>
    request(`/conversations/${id}`, { method: "DELETE" }),

  listMessages: (id) => request(`/conversations/${id}/messages`),

  sendMessage: (id, content) =>
    request(`/conversations/${id}/messages`, {
      method: "POST",
      body: { content },
    }),
};
