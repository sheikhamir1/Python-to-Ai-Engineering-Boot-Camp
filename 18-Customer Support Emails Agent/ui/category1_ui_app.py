"""Category 1 - Streamlit UI for the email-triage backend."""

from __future__ import annotations

import os

import requests
import streamlit as st

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")

st.set_page_config(page_title="Email Triage - Category 1", page_icon="✉️", layout="wide")
st.title("Category 1 - Customer Support Email Triage")
st.caption("LangGraph + FastAPI + FastMCP + Streamlit")

with st.sidebar:
    st.header("Connection")
    api_base = st.text_input("FastAPI base URL", value=API_BASE)
    st.session_state["api_base"] = api_base

# --- session state defaults ---
st.session_state.setdefault("last_thread_id", "")
st.session_state.setdefault("pending_interrupt", None)

tab_triage, tab_resume, tab_state = st.tabs(["Triage", "Resume", "Thread State"])

# ===================== TRIAGE TAB =====================
with tab_triage:
    st.subheader("Triage an email")
    email_content = st.text_area("Email content", height=160, placeholder="How do I reset my password?")
    sender_email = st.text_input("Sender email", value="user@example.com")
    email_id = st.text_input("Email id (optional)")
    thread_id = st.text_input("Thread id (optional)")

    if st.button("Triage", type="primary"):
        payload = {"email_content": email_content, "sender_email": sender_email}
        if email_id:
            payload["email_id"] = email_id
        if thread_id:
            payload["thread_id"] = thread_id
        try:
            r = requests.post(f"{api_base}/api/triage", json=payload, timeout=120)
            r.raise_for_status()
            data = r.json()
            st.session_state["last_thread_id"] = data["thread_id"]

            if data["status"] == "interrupted":
                # Surface the human-in-the-loop request inline.
                st.warning("⏸ Paused for human review — please approve or reject below.")
                st.session_state["pending_interrupt"] = data
                st.json(data.get("classification") or {})
            else:
                st.success(f"Status: {data['status']}  |  thread_id: {data['thread_id']}")
                if data.get("classification"):
                    st.json(data["classification"])
                if data.get("draft_response"):
                    st.text_area("Draft response", value=data["draft_response"], height=200)
        except Exception as exc:
            st.error(f"Request failed: {exc}")

    # Inline approval form shown whenever a run is paused.
    pending = st.session_state.get("pending_interrupt")
    if pending and pending.get("status") == "interrupted":
        st.markdown("---")
        st.subheader("Human Review Required")
        tid = pending["thread_id"]
        st.write(f"**Thread:** `{tid}`")
        cls = pending.get("classification") or {}
        st.write(f"**Intent:** {cls.get('intent')}  |  **Urgency:** {cls.get('urgency')}")
        original = None
        # fetch original email from state
        try:
            stt = requests.get(f"{api_base}/api/threads/{tid}", timeout=30).json().get("state", {})
            original = stt.get("email_content")
        except Exception:
            pass
        if original:
            st.text_area("Original email", value=original, height=120, disabled=True)
        edited = st.text_area(
            "Draft response (editable)",
            value=pending.get("draft_response") or "",
            height=200,
            key="pending_edited",
        )
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("✅ Approve", type="primary"):
                try:
                    r = requests.post(f"{api_base}/api/triage/{tid}/resume", json={"approved": True}, timeout=120)
                    r.raise_for_status()
                    d = r.json()
                    st.success(f"Resumed: {d['status']}")
                    if d.get("draft_response"):
                        st.text_area("Final response", value=d["draft_response"], height=200)
                    st.session_state["pending_interrupt"] = None
                except Exception as exc:
                    st.error(f"Resume failed: {exc}")
        with col2:
            if st.button("✏️ Approve (edited)"):
                try:
                    r = requests.post(f"{api_base}/api/triage/{tid}/resume", json={"approved": True, "edited_response": edited}, timeout=120)
                    r.raise_for_status()
                    d = r.json()
                    st.success(f"Resumed: {d['status']}")
                    if d.get("draft_response"):
                        st.text_area("Final response", value=d["draft_response"], height=200)
                    st.session_state["pending_interrupt"] = None
                except Exception as exc:
                    st.error(f"Resume failed: {exc}")
        with col3:
            if st.button("❌ Reject"):
                try:
                    r = requests.post(f"{api_base}/api/triage/{tid}/resume", json={"approved": False}, timeout=120)
                    r.raise_for_status()
                    d = r.json()
                    st.warning(f"Rejected: {d['status']}")
                    st.session_state["pending_interrupt"] = None
                except Exception as exc:
                    st.error(f"Resume failed: {exc}")

# ===================== RESUME TAB =====================
with tab_resume:
    st.subheader("Resume an interrupted run (manual)")
    rid = st.text_input("Thread id", value=st.session_state.get("last_thread_id", ""))
    approved = st.checkbox("Approved", value=True)
    edited = st.text_area("Edited response (optional)")
    if st.button("Resume"):
        payload = {"approved": approved}
        if edited:
            payload["edited_response"] = edited
        try:
            r = requests.post(f"{api_base}/api/triage/{rid}/resume", json=payload, timeout=120)
            r.raise_for_status()
            data = r.json()
            st.success(f"Resumed: {data['status']}")
            if data.get("draft_response"):
                st.text_area("Final response", value=data["draft_response"], height=200)
        except Exception as exc:
            st.error(f"Request failed: {exc}")

# ===================== THREAD STATE TAB =====================
with tab_state:
    st.subheader("Inspect thread state")
    sid = st.text_input("Thread id", value=st.session_state.get("last_thread_id", ""), key="state_tid")
    if st.button("Fetch state"):
        try:
            r = requests.get(f"{api_base}/api/threads/{sid}", timeout=30)
            r.raise_for_status()
            st.json(r.json())
        except Exception as exc:
            st.error(f"Request failed: {exc}")
