import json
import os

import requests
import sseclient
import streamlit as st
from urllib.parse import quote

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
API_V1 = f"{BACKEND_URL}/api/v1"

DEFAULT_TIMEOUT = 30
CHAT_TIMEOUT = 180
STREAM_TIMEOUT = 300


# ---------------------------------------------------------------------------
# Session state helpers
# ---------------------------------------------------------------------------
def init_session_state():
    defaults = {
        "access_token": None,
        "user": None,
        "current_project_id": None,
        "page": "login",
        "chat_conversation_id": None,
        "editing_project_id": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def is_authenticated():
    return st.session_state.get("access_token") is not None


def get_auth_headers():
    token = st.session_state.get("access_token")
    if not token:
        return {}
    return {"Authorization": f"Bearer {token}"}


def _extract_error(resp, fallback="Request failed."):
    """Extract a human-readable error from any backend response shape.

    The backend returns either FastAPI's default {"detail": ...} envelope or
    the custom {"error": {"code", "message"}} envelope.
    """
    try:
        body = resp.json()
    except ValueError:
        return f"{fallback} (HTTP {resp.status_code})"
    if isinstance(body, dict):
        error = body.get("error")
        if isinstance(error, dict) and error.get("message"):
            return str(error["message"])
        detail = body.get("detail")
        if isinstance(detail, str) and detail:
            return detail
        if isinstance(detail, list) and detail:
            first = detail[0]
            if isinstance(first, dict) and first.get("msg"):
                return str(first["msg"])
    return fallback


def api_request(method, endpoint, stream=False, timeout=DEFAULT_TIMEOUT, **kwargs):
    url = f"{API_V1}{endpoint}"
    headers = kwargs.pop("headers", {})
    headers.update(get_auth_headers())
    if "json" in kwargs and kwargs["json"] is not None:
        headers.setdefault("Content-Type", "application/json")
    try:
        response = requests.request(method, url, headers=headers, timeout=timeout, stream=stream, **kwargs)
        if response.status_code == 401:
            st.session_state["access_token"] = None
            st.session_state["user"] = None
            st.session_state["page"] = "login"
            st.rerun()
        return response
    except requests.exceptions.ConnectionError:
        st.error("Cannot connect to backend. Is the FastAPI server running?")
        return None
    except Exception as e:
        st.error(f"Request failed: {e}")
        return None


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
def render_sidebar():
    with st.sidebar:
        st.markdown("---")
        try:
            health_resp = requests.get(f"{BACKEND_URL}/health", timeout=5)
            if health_resp.status_code == 200:
                st.caption("✅ Backend: Connected")
            else:
                st.caption("❌ Backend: Disconnected")
        except Exception:
            st.caption("❌ Backend: Disconnected")
        if is_authenticated():
            user = st.session_state.get("user", {})
            st.markdown("---")
            st.markdown(f"**{user.get('name', 'User')}**")
            st.caption(user.get("email", ""))
            if st.button("Logout", use_container_width=True):
                st.session_state["access_token"] = None
                st.session_state["user"] = None
                st.session_state["chat_conversation_id"] = None
                st.session_state["page"] = "login"
                st.rerun()


# ---------------------------------------------------------------------------
# Auth pages
# ---------------------------------------------------------------------------
def render_login():
    st.title("🔐 Login")
    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", use_container_width=True)
        if submitted:
            if not email or not password:
                st.warning("Please enter email and password.")
                return
            resp = api_request("POST", "/auth/login", json={"email": email, "password": password})
            if resp and resp.status_code == 200:
                data = resp.json()
                st.session_state["access_token"] = data["access_token"]
                st.session_state["user"] = data["user"]
                st.session_state["page"] = "dashboard"
                st.rerun()
            elif resp:
                st.error(_extract_error(resp, "Login failed."))
    col1, col2 = st.columns(2)
    with col1:
        if st.button("Register", use_container_width=True):
            st.session_state["page"] = "register"
            st.rerun()
    with col2:
        if st.button("Forgot Password?", use_container_width=True):
            st.session_state["page"] = "forgot_password"
            st.rerun()


def render_register():
    st.title("📝 Register")
    with st.form("register_form"):
        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Register", use_container_width=True)
        if submitted:
            if not name or not email or not password:
                st.warning("Please fill in all fields.")
                return
            resp = api_request("POST", "/auth/register", json={"name": name, "email": email, "password": password})
            if resp and resp.status_code == 200:
                data = resp.json()
                st.session_state["access_token"] = data["access_token"]
                st.session_state["user"] = data["user"]
                st.session_state["page"] = "dashboard"
                st.success("Registered successfully!")
                st.rerun()
            elif resp:
                st.error(_extract_error(resp, "Registration failed."))
    if st.button("Back to Login", use_container_width=True):
        st.session_state["page"] = "login"
        st.rerun()


def render_forgot_password():
    st.title("🔑 Forgot Password")
    with st.form("forgot_form"):
        email = st.text_input("Email")
        submitted = st.form_submit_button("Send Reset Link", use_container_width=True)
        if submitted:
            if not email:
                st.warning("Please enter your email.")
                return
            resp = api_request("POST", "/auth/forgot-password", json={"email": email})
            if resp and resp.status_code == 200:
                st.success("If an account exists, a reset link was sent.")
            elif resp:
                st.error(_extract_error(resp, "Request failed."))
    st.markdown("---")
    st.markdown("### Reset Password")
    st.caption("Enter the reset token you received and your new password.")
    with st.form("reset_form"):
        token = st.text_input("Reset Token")
        new_password = st.text_input("New Password", type="password")
        submitted = st.form_submit_button("Reset Password", use_container_width=True)
        if submitted:
            if not token or not new_password:
                st.warning("Please enter both token and new password.")
                return
            resp = api_request("POST", "/auth/reset-password", json={"token": token, "new_password": new_password})
            if resp and resp.status_code == 200:
                st.success("Password has been reset.")
                st.session_state["page"] = "login"
                st.rerun()
            elif resp:
                st.error(_extract_error(resp, "Reset failed."))
    if st.button("Back to Login", use_container_width=True):
        st.session_state["page"] = "login"
        st.rerun()


# ---------------------------------------------------------------------------
# Project management
# ---------------------------------------------------------------------------
def render_dashboard():
    user = st.session_state.get("user", {})
    st.title(f"👋 Welcome, {user.get('name', 'User')}")
    st.caption("Manage your codebase investigation projects")

    with st.expander("➕ Create New Project", expanded=False):
        with st.form("create_project"):
            name = st.text_input("Project Name")
            description = st.text_area("Description")
            submitted = st.form_submit_button("Create Project")
            if submitted:
                if not name:
                    st.warning("Please enter a project name.")
                else:
                    resp = api_request("POST", "/projects/", json={"name": name, "description": description or None})
                    if resp and resp.status_code == 200:
                        st.success("Project created!")
                        st.rerun()
                    elif resp:
                        st.error(_extract_error(resp, "Failed to create project."))

    st.subheader("Your Projects")
    resp = api_request("GET", "/projects/")
    if resp and resp.status_code == 200:
        projects = resp.json()
        if not projects:
            st.info("No projects yet. Create one above!")
        for proj in projects:
            with st.container(border=True):
                col1, col2, col3, col4 = st.columns([3, 1, 1, 1])
                with col1:
                    st.markdown(f"### {proj['name']}")
                    if proj.get("description"):
                        st.caption(proj["description"])
                with col2:
                    if st.button("Open", key=f"open_{proj['id']}", use_container_width=True):
                        st.session_state["current_project_id"] = proj["id"]
                        st.session_state["page"] = "project_detail"
                        st.rerun()
                with col3:
                    if st.button("Edit", key=f"edit_{proj['id']}", use_container_width=True):
                        if st.session_state.get("editing_project_id") == str(proj["id"]):
                            st.session_state["editing_project_id"] = None
                        else:
                            st.session_state["editing_project_id"] = str(proj["id"])
                        st.rerun()
                with col4:
                    if st.button("Delete", key=f"del_{proj['id']}", use_container_width=True):
                        resp_del = api_request("DELETE", f"/projects/{proj['id']}")
                        if resp_del and resp_del.status_code == 204:
                            st.success("Deleted.")
                            st.rerun()
                        elif resp_del:
                            st.error(_extract_error(resp_del, "Failed to delete."))
                if st.session_state.get("editing_project_id") == str(proj["id"]):
                    with st.form(f"edit_form_{proj['id']}"):
                        new_name = st.text_input("Name", value=proj["name"])
                        new_desc = st.text_area("Description", value=proj.get("description") or "")
                        save = st.form_submit_button("Save")
                        cancel = st.form_submit_button("Cancel")
                        if save:
                            resp_upd = api_request(
                                "PATCH",
                                f"/projects/{proj['id']}",
                                json={"name": new_name, "description": new_desc or None},
                            )
                            if resp_upd and resp_upd.status_code == 200:
                                st.success("Updated!")
                                st.session_state["editing_project_id"] = None
                                st.rerun()
                            elif resp_upd:
                                st.error(_extract_error(resp_upd, "Update failed."))
                        if cancel:
                            st.session_state["editing_project_id"] = None
                            st.rerun()
    elif resp:
        st.error(_extract_error(resp, "Failed to load projects."))


# ---------------------------------------------------------------------------
# Project detail page
# ---------------------------------------------------------------------------
def render_project_detail():
    project_id = st.session_state.get("current_project_id")
    if not project_id:
        st.warning("No project selected.")
        if st.button("Back to Dashboard"):
            st.session_state["page"] = "dashboard"
            st.rerun()
        return
    resp = api_request("GET", f"/projects/{project_id}")
    if not resp or resp.status_code != 200:
        st.error("Project not found.")
        if st.button("Back to Dashboard"):
            st.session_state["page"] = "dashboard"
            st.rerun()
        return
    project = resp.json()
    st.title(f"📁 {project['name']}")
    if project.get("description"):
        st.caption(project["description"])

    tab_names = ["📦 Repository", "📄 Files", "🔍 Search", "💬 Chat", "🏗️ Architecture", "📚 Documents"]
    tabs = st.tabs(tab_names)
    with tabs[0]:
        render_repository_tab(project_id)
    with tabs[1]:
        render_files_tab(project_id)
    with tabs[2]:
        render_search_tab(project_id)
    with tabs[3]:
        render_chat_tab(project_id)
    with tabs[4]:
        render_architecture_tab(project_id)
    with tabs[5]:
        render_documents_tab(project_id)

    if st.button("← Back to Dashboard", use_container_width=True):
        st.session_state["page"] = "dashboard"
        st.session_state["current_project_id"] = None
        st.rerun()


# ---------------------------------------------------------------------------
# Repository tab
# ---------------------------------------------------------------------------
def render_repository_tab(project_id):
    st.subheader("Repository")

    status_resp = api_request("GET", f"/projects/{project_id}/repository/status")
    status = "unknown"
    if status_resp and status_resp.status_code == 200:
        status = status_resp.json().get("status", "unknown")
    if status == "connected":
        st.success(f"Status: {status}")
    elif status == "indexed":
        st.success(f"Status: {status}")
    elif status == "not_connected":
        st.warning("No repository connected.")
    elif status == "failed":
        st.error(f"Status: {status}")
    else:
        st.info(f"Status: {status}")

    repo_resp = api_request("GET", f"/projects/{project_id}/repository/")
    repo_data = None
    if repo_resp and repo_resp.status_code == 200:
        repo_data = repo_resp.json()
        with st.container(border=True):
            st.markdown(f"**URL:** `{repo_data.get('url', '')}`")
            st.markdown(f"**Branch:** `{repo_data.get('branch', 'main')}`")
            if repo_data.get("language"):
                st.markdown(f"**Language:** `{repo_data['language']}`")
            if repo_data.get("commit_hash"):
                st.markdown(f"**Commit:** `{repo_data['commit_hash'][:12]}`")
            if repo_data.get("index_progress") is not None:
                progress = repo_data["index_progress"]
                st.progress(progress / 100)
                st.caption(f"Index Progress: {progress}%")

    with st.expander("🔗 Connect Repository", expanded=(repo_data is None)):
        with st.form("connect_repo"):
            repo_url = st.text_input("Repository URL", placeholder="https://github.com/owner/repo")
            branch = st.text_input("Branch", value="")
            submitted = st.form_submit_button("Connect")
            if submitted:
                if not repo_url:
                    st.warning("Please enter a repository URL.")
                else:
                    resp = api_request(
                        "POST",
                        f"/projects/{project_id}/repository/connect",
                        json={"url": repo_url, "branch": branch},
                    )
                    if resp and resp.status_code == 200:
                        st.success("Repository connected!")
                        st.rerun()
                    elif resp:
                        st.error(_extract_error(resp, "Failed to connect repository."))

    if repo_data:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🚀 Start Indexing", use_container_width=True):
                idx_resp = api_request("POST", f"/projects/{project_id}/repository/index", timeout=60)
                if idx_resp and idx_resp.status_code == 200:
                    job_id = idx_resp.json().get("job_id")
                    st.success(f"Indexing started! Job ID: {job_id}")
                elif idx_resp:
                    st.error(_extract_error(idx_resp, "Failed to start indexing."))
        with col2:
            if st.button("🔄 Refresh Progress", use_container_width=True):
                st.rerun()


# ---------------------------------------------------------------------------
# Files tab
# ---------------------------------------------------------------------------
def render_files_tab(project_id):
    st.subheader("Files")
    files_resp = api_request("GET", f"/projects/{project_id}/files/")
    if files_resp and files_resp.status_code == 200:
        files = files_resp.json()
        if not files:
            st.info("No files indexed yet. Connect and index a repository first.")
            return
        file_paths = [f["path"] for f in files]
        selected_path = st.selectbox("Select a file", file_paths)
        if selected_path:
            encoded_path = quote(selected_path, safe="/")
            content_resp = api_request("GET", f"/projects/{project_id}/files/{encoded_path}/content")
            if content_resp and content_resp.status_code == 200:
                content_data = content_resp.json()
                st.caption(
                    f"Language: {content_data.get('language', 'N/A')} | Type: {content_data.get('file_type', 'N/A')}"
                )
                st.code(content_data.get("content", ""), language=content_data.get("language") or "python")
            elif content_resp:
                st.error(_extract_error(content_resp, "Failed to load file content."))
    elif files_resp:
        st.error(_extract_error(files_resp, "Failed to load files."))


# ---------------------------------------------------------------------------
# Search tab
# ---------------------------------------------------------------------------
def render_search_tab(project_id):
    st.subheader("Search Code")
    query = st.text_input("Search query", placeholder="e.g. authentication middleware")
    if st.button("Search", use_container_width=True) and query:
        resp = api_request("POST", f"/projects/{project_id}/search/", params={"query": query}, timeout=CHAT_TIMEOUT)
        if resp and resp.status_code == 200:
            results = resp.json()
            if not results:
                st.info("No results found.")
            for i, result in enumerate(results, 1):
                with st.container(border=True):
                    st.markdown(f"**Result {i}** — `{result.get('file_path', '')}`")
                    if result.get("symbol_name"):
                        st.caption(f"Symbol: {result.get('symbol_name')} ({result.get('symbol_type', '')})")
                    score = result.get("relevance_score")
                    if score is not None:
                        st.caption(f"Score: {score:.4f}" if isinstance(score, (int, float)) else f"Score: {score}")
                    content = result.get("content", "")
                    if len(content) > 500:
                        st.code(content[:500] + "...", language=result.get("language") or "python")
                        with st.expander("Show full content"):
                            st.code(content, language=result.get("language") or "python")
                    else:
                        st.code(content, language=result.get("language") or "python")
        elif resp:
            st.error(_extract_error(resp, "Search failed."))


# ---------------------------------------------------------------------------
# Chat tab
# ---------------------------------------------------------------------------
def render_chat_tab(project_id):
    st.subheader("Chat with your Codebase")

    conv_resp = api_request("GET", f"/projects/{project_id}/conversations/")
    conversations = []
    if conv_resp and conv_resp.status_code == 200:
        conversations = conv_resp.json()

    if not conversations:
        st.info("No conversations yet. Create one to start chatting.")
        if st.button("Create First Conversation", use_container_width=True):
            create_resp = api_request(
                "POST", f"/projects/{project_id}/conversations/", json={"title": "New Conversation"}
            )
            if create_resp and create_resp.status_code == 200:
                new_conv = create_resp.json()
                st.session_state["chat_conversation_id"] = new_conv["id"]
                st.rerun()
            elif create_resp:
                st.error(_extract_error(create_resp, "Failed to create conversation."))
        return

    conv_options = {f"{c['title']} ({c['id'][:8]})": c["id"] for c in conversations}
    current_conv_id = st.session_state.get("chat_conversation_id")
    current_label = None
    for label, cid in conv_options.items():
        if cid == current_conv_id:
            current_label = label
            break
    if not current_label:
        current_label = list(conv_options.keys())[0]
    selected_conv_label = st.selectbox(
        "Conversation", list(conv_options.keys()), index=list(conv_options.keys()).index(current_label)
    )
    selected_conv_id = conv_options.get(selected_conv_label)
    if selected_conv_id != current_conv_id:
        st.session_state["chat_conversation_id"] = selected_conv_id

    col1, col2 = st.columns([2, 1])
    with col1:
        if st.button("Create New", use_container_width=True):
            create_resp = api_request(
                "POST", f"/projects/{project_id}/conversations/", json={"title": "New Conversation"}
            )
            if create_resp and create_resp.status_code == 200:
                new_conv = create_resp.json()
                st.session_state["chat_conversation_id"] = new_conv["id"]
                st.rerun()
            elif create_resp:
                st.error(_extract_error(create_resp, "Failed to create conversation."))
    with col2:
        if selected_conv_id and st.button("Delete Conv", use_container_width=True):
            del_resp = api_request("DELETE", f"/projects/{project_id}/conversations/{selected_conv_id}")
            if del_resp and del_resp.status_code == 204:
                st.success("Conversation deleted.")
                st.session_state["chat_conversation_id"] = None
                st.rerun()
            elif del_resp:
                st.error(_extract_error(del_resp, "Failed to delete conversation."))

    conversation_id = selected_conv_id
    if not conversation_id:
        st.info("Select or create a conversation to start chatting.")
        return

    msgs_resp = api_request("GET", f"/projects/{project_id}/conversations/{conversation_id}/messages")
    messages = []
    if msgs_resp and msgs_resp.status_code == 200:
        messages = msgs_resp.json()
    for msg in messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if prompt := st.chat_input("Ask a question about your codebase..."):
        with st.chat_message("user"):
            st.markdown(prompt)
        chat_resp = api_request(
            "POST",
            f"/projects/{project_id}/chat/",
            json={"conversation_id": conversation_id, "content": prompt},
            timeout=CHAT_TIMEOUT,
        )
        if chat_resp and chat_resp.status_code == 200:
            st.rerun()
        elif chat_resp:
            st.error(_extract_error(chat_resp, "Chat failed."))

    with st.expander("⚡ Stream Chat (SSE)", expanded=False):
        stream_prompt = st.text_input("Stream prompt", key="stream_prompt")
        if st.button("Send Stream Request", use_container_width=True) and stream_prompt:
            _stream_chat(project_id, conversation_id, stream_prompt)


def _stream_chat(project_id, conversation_id, prompt):
    stream_resp = api_request(
        "POST",
        f"/projects/{project_id}/chat/stream",
        json={"conversation_id": conversation_id, "content": prompt},
        stream=True,
        timeout=STREAM_TIMEOUT,
    )
    if not stream_resp or stream_resp.status_code != 200:
        if stream_resp:
            st.error(_extract_error(stream_resp, "Stream chat failed."))
        return
    with st.chat_message("assistant"):
        placeholder = st.empty()
        full_text = ""
        sources = []
        try:
            client = sseclient.SSEClient(stream_resp)
            for event in client.events():
                if event.event == "sources":
                    try:
                        sources = json.loads(event.data) if event.data else []
                    except ValueError:
                        sources = []
                elif event.event == "done" or event.data == "[DONE]":
                    break
                elif event.data:
                    full_text += event.data
                    placeholder.markdown(full_text + "▌")
            placeholder.markdown(full_text)
            if sources:
                with st.expander("Sources"):
                    for src in sources:
                        path = src.get("file_path", "")
                        start = src.get("start_line")
                        end = src.get("end_line")
                        st.caption(f"`{path}:{start}-{end}`")
        except Exception as e:
            st.error(f"Stream error: {e}")
    st.rerun()


# ---------------------------------------------------------------------------
# Architecture tab
# ---------------------------------------------------------------------------
def render_architecture_tab(project_id):
    st.subheader("Architecture Overview")
    if st.button("🔄 Refresh Architecture", use_container_width=True):
        st.rerun()
    arch_resp = api_request("GET", f"/projects/{project_id}/architecture/", timeout=CHAT_TIMEOUT)
    if arch_resp and arch_resp.status_code == 200:
        arch_data = arch_resp.json()
        components = arch_data.get("components", [])
        graph = arch_data.get("dependency_graph", {})
        services = arch_data.get("services", [])

        m1, m2, m3 = st.columns(3)
        m1.metric("Components", len(components))
        m2.metric("Dependencies", len(graph.get("edges", [])))
        m3.metric("Services", len(services))

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### Components")
            if not components:
                st.info("No components found.")
            for comp in components:
                with st.container(border=True):
                    st.markdown(f"**{comp.get('name', 'Unknown')}** (`{comp.get('type', '')}`)")
                    st.caption(f"Files: {comp.get('file_count', 0)}")
                    if comp.get("files"):
                        with st.expander("Files"):
                            for f in comp["files"][:20]:
                                st.code(f, language="text")
                    if comp.get("dependencies"):
                        st.caption("Dependencies: " + ", ".join(comp["dependencies"][:10]))
        with col2:
            st.markdown("### Dependency Graph")
            nodes = graph.get("nodes", [])
            edges = graph.get("edges", [])
            if nodes:
                node_text = "\n".join([f"- {n['name']}" for n in nodes])
                st.code(node_text, language="text")
            else:
                st.info("No nodes found.")
            if edges:
                st.markdown("**Edges**")
                edge_text = "\n".join([f"- {e['from']} → {e['to']}" for e in edges[:30]])
                st.code(edge_text, language="text")
            st.markdown("### Services")
            if not services:
                st.info("No services found.")
            for svc in services:
                with st.container(border=True):
                    st.markdown(f"**{svc.get('name', 'Unknown')}**")
                    st.caption(f"Files: {svc.get('file_count', 0)}")
                    if svc.get("files"):
                        with st.expander("Files"):
                            for f in svc["files"][:20]:
                                st.code(f, language="text")
    elif arch_resp:
        st.error(_extract_error(arch_resp, "Failed to load architecture."))


# ---------------------------------------------------------------------------
# Documents tab
# ---------------------------------------------------------------------------
def render_documents_tab(project_id):
    st.subheader("Documents")
    docs_resp = api_request("GET", f"/projects/{project_id}/documents/")
    if docs_resp and docs_resp.status_code == 200:
        docs = docs_resp.json()
        if not docs:
            st.info("No documentation files found.")
        for doc in docs:
            with st.container(border=True):
                st.markdown(f"**{doc.get('path', 'Unknown')}**")
                st.caption(f"Language: {doc.get('language', 'N/A')} | Size: {doc.get('size', 0)} bytes")
    elif docs_resp:
        st.error(_extract_error(docs_resp, "Failed to load documents."))


# ---------------------------------------------------------------------------
# Main app
# ---------------------------------------------------------------------------
def main():
    st.set_page_config(
        page_title="AI Codebase Investigator",
        page_icon="🔍",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    init_session_state()
    page = st.session_state.get("page", "login")
    if not is_authenticated() and page not in ("login", "register", "forgot_password"):
        page = "login"
        st.session_state["page"] = "login"

    render_sidebar()

    if page == "login":
        render_login()
    elif page == "register":
        render_register()
    elif page == "forgot_password":
        render_forgot_password()
    elif page == "dashboard":
        render_dashboard()
    elif page == "project_detail":
        render_project_detail()
    else:
        render_login()


if __name__ == "__main__":
    main()
