import sys
sys.path.append(r"C:\Users\unmes\agent_dev\project_management")

import streamlit as st
from pprint import pformat

from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from models.archive.fetch_agent import agent


# -------------------------------------------------------
# Page Config
# -------------------------------------------------------

st.set_page_config(
    page_title="ServicePilot AI",
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 ServicePilot AI")
st.caption("Intelligent ServiceNow Operations Assistant")

st.divider()

st.markdown(
    """
**Route:** reasoning &nbsp;&nbsp;&nbsp;
**Status:** 🟢 Connected
"""
)

st.divider()


# -------------------------------------------------------
# Session State
# -------------------------------------------------------

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "tool_history" not in st.session_state:
    st.session_state.tool_history = []

if "ticket_data" not in st.session_state:
    st.session_state.ticket_data = None


# -------------------------------------------------------
# Layout
# -------------------------------------------------------

chat_col, tool_col, ticket_col = st.columns([2.5, 1.2, 2])


# =======================================================
# Conversation
# =======================================================

with chat_col:

    st.subheader("💬 Conversation")

    chat_container = st.container(height=600)

    with chat_container:

        if not st.session_state.chat_history:
            st.info("Ask anything about your ServiceNow instance.")

        for role, content in st.session_state.chat_history:

            if role == "user":
                st.markdown(f"### 👤 User")
                st.write(content)

            else:
                st.markdown(f"### 🤖 ServicePilot")
                st.write(content)

            st.divider()


# =======================================================
# Tool Activity
# =======================================================

with tool_col:

    st.subheader("🛠 Tool Activity")

    tool_container = st.container(height=600)

    with tool_container:

        if not st.session_state.tool_history:
            st.info("No tools executed yet.")

        for tool in st.session_state.tool_history[::-1]:

            st.markdown(f"**Tool**")
            st.code(tool["tool"])

            st.markdown("**Status**")
            st.success(tool["status"])

            if tool.get("table"):
                st.markdown("**Table**")
                st.write(tool["table"])

            if tool.get("records") is not None:
                st.markdown("**Records**")
                st.write(tool["records"])

            st.divider()


# =======================================================
# Ticket Details
# =======================================================

with ticket_col:

    st.subheader("🎫 Ticket Details")

    ticket_container = st.container(height=600)

    with ticket_container:

        if st.session_state.ticket_data is None:

            st.info("No ticket selected.")

        else:

            record = st.session_state.ticket_data

            important_fields = [

                "number",
                "short_description",
                "description",
                "priority",
                "state",
                "category",
                "assignment_group",
                "assigned_to",
                "opened_at",
                "sys_created_on",
                "sys_updated_on",
                "work_notes",
                "comments",
            ]

            for field in important_fields:

                if field in record:

                    st.markdown(f"**{field.replace('_',' ').title()}**")

                    value = record[field]

                    if isinstance(value, list):

                        for item in value:
                            st.write(item)

                    else:
                        st.write(value)

                    st.divider()


# =======================================================
# Prompt
# =======================================================

prompt = st.chat_input("Ask ServicePilot...")


# =======================================================
# Invoke Agent
# =======================================================

if prompt:

    st.session_state.chat_history.append(("user", prompt))

    with st.spinner("Thinking..."):

        response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ]
            }
        )

    assistant_reply = ""

    st.session_state.tool_history.clear()

    st.session_state.ticket_data = None

    for msg in response["messages"]:

        # --------------------------
        # Human
        # --------------------------

        if isinstance(msg, HumanMessage):
            continue

        # --------------------------
        # AI
        # --------------------------

        elif isinstance(msg, AIMessage):

            if msg.content:
                assistant_reply = msg.content

        # --------------------------
        # Tool
        # --------------------------

        elif isinstance(msg, ToolMessage):

            st.session_state.tool_history.append(
                {
                    "tool": msg.name,
                    "status": "Executed",
                }
            )

            try:

                import json

                tool_output = json.loads(msg.content)

                if tool_output.get("success"):

                    st.session_state.tool_history[-1]["table"] = tool_output.get(
                        "table"
                    )

                    st.session_state.tool_history[-1]["records"] = tool_output.get(
                        "count"
                    )

                    if tool_output.get("records"):

                        st.session_state.ticket_data = tool_output["records"][0]

            except Exception:
                pass

    if assistant_reply == "":
        assistant_reply = "No response generated."

    st.session_state.chat_history.append(
        (
            "assistant",
            assistant_reply,
        )
    )

    st.rerun()