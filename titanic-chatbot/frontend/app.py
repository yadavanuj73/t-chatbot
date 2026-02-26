from __future__ import annotations

import base64

import requests
import streamlit as st


API_URL = "http://127.0.0.1:8000/chat"

st.set_page_config(page_title="Titanic Dataset Chatbot", layout="wide")
st.title("Titanic Dataset Chatbot")
st.caption("Ask questions about the Titanic dataset in plain English.")


if "messages" not in st.session_state:
    st.session_state.messages = []


def render_messages():
    for msg in st.session_state.messages:
        role = msg.get("role", "assistant")
        with st.chat_message(role):
            text = msg.get("text")
            if text:
                st.markdown(text)
            image_bytes = msg.get("image")
            if image_bytes:
                st.image(image_bytes, use_column_width=True)


render_messages()

prompt = st.chat_input("Ask about the Titanic dataset...")

if prompt:
    # Show user message
    st.session_state.messages.append({"role": "user", "text": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Call backend
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    API_URL,
                    json={"question": prompt},
                    timeout=120,
                )
                response.raise_for_status()
                data = response.json()
                answer = data.get("answer", "")
                chart_b64 = data.get("chart_base64")
            except Exception as exc:  # noqa: BLE001
                answer = f"Error contacting backend: {exc}"
                chart_b64 = None

            st.markdown(answer)
            assistant_message = {"role": "assistant", "text": answer}

            if chart_b64:
                image_bytes = base64.b64decode(chart_b64)
                st.image(image_bytes, use_column_width=True)
                assistant_message["image"] = image_bytes

            st.session_state.messages.append(assistant_message)

