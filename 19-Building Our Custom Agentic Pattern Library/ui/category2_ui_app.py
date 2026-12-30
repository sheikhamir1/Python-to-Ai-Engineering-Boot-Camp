"""Category 2 - Streamlit UI for workflow patterns and the arithmetic agent."""

from __future__ import annotations

import os
import requests
import streamlit as st

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:8000")

st.set_page_config(page_title="Workflows - Category 2", page_icon="🔁", layout="wide")
st.title("Category 2 - Workflow Patterns & Arithmetic Agent")
st.caption("LangGraph + FastAPI + FastMCP + Streamlit")

with st.sidebar:
    st.header("Connection")
    api_base = st.text_input("FastAPI base URL", value=API_BASE)
    st.session_state["api_base"] = api_base

tab_wf, tab_agent = st.tabs(["Workflows", "Arithmetic Agent"])

with tab_wf:
    st.subheader("Run a workflow pattern")
    pattern = st.selectbox("Pattern", ["parallel", "prompt_chain", "router", "orchestrator", "evaluator"])
    topic = st.text_input("Topic / request", value="cats")
    if st.button("Run", type="primary"):
        try:
            r = requests.post(f"{api_base}/api/run", json={"pattern": pattern, "topic": topic}, timeout=300)
            r.raise_for_status()
            data = r.json()
            st.success(f"Pattern: {data['pattern']}  |  thread: {data['thread_id']}")
            res = data.get("result", {})
            if "combined" in res:
                st.text_area("Combined output", value=res["combined"], height=300)
            if "final" in res:
                st.text_area("Final", value=res["final"], height=300)
            if "output" in res:
                st.text_area("Output", value=res["output"], height=300)
            if "final_report" in res:
                st.text_area("Report", value=res["final_report"], height=300)
            if "joke" in res:
                st.text_area("Joke", value=res["joke"], height=120)
                st.write("Score:", res.get("score"), "Iterations:", res.get("iterations"))
                
            st.json({k: v for k, v in res.items() if k not in ("combined", "final", "output", "final_report", "joke", "messages")})
        except Exception as exc:
            st.error(f"Request failed: {exc}")

with tab_agent:
    st.subheader("Arithmetic agent")
    if "agent_thread" not in st.session_state:
        st.session_state["agent_thread"] = ""
    msg = st.text_input("Message", value="What is (3 + 5) * 2?")
    if st.button("Send"):
        try:
            r = requests.post(f"{api_base}/api/agent", json={"message": msg, "thread_id": st.session_state["agent_thread"] or None}, timeout=120)
            r.raise_for_status()
            data = r.json()
            st.session_state["agent_thread"] = data["thread_id"]
            if data["status"] == "interrupted":
                st.warning("Paused for approval.")
            else:
                st.success(f"Answer: {data['answer']}")
        except Exception as exc:
            st.error(f"Request failed: {exc}")
    # resume (email approval)
    st.markdown("---")
    st.subheader("Resume agent (email approval)")
    rid = st.text_input("Thread id", value=st.session_state.get("agent_thread", ""))
    approved = st.checkbox("Approved", value=True)
    if st.button("Resume agent"):
        try:
            r = requests.post(f"{api_base}/api/agent/{rid}/resume", json={"approved": approved}, timeout=120)
            r.raise_for_status()
            data = r.json()
            st.success(f"Status: {data['status']}  Answer: {data['answer']}")
        except Exception as exc:
            st.error(f"Request failed: {exc}")
