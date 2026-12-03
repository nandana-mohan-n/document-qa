
import streamlit as st
import hashlib

from pdf_processor import extract_pdf_chunks
from rag_engine import RAGEngine


st.set_page_config(
    page_title="Document Q&A",
    page_icon="📚",
    layout="wide"
)

# Initialize session state

if "messages" not in st.session_state:
    st.session_state.messages = []

if "engine" not in st.session_state:
    st.session_state.engine = None

if "file_signature" not in st.session_state:
    st.session_state.file_signature = None


# Sidebar

with st.sidebar:

    st.title("📂 Your Documents")

    uploaded_files = st.file_uploader(
        "Upload up to 3 PDF documents",
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:

        st.caption(
            f"{len(uploaded_files)} document(s) selected"
        )

        for file in uploaded_files:
            st.write(f"📄 {file.name}")

    valid_upload = 1 <= len(uploaded_files) <= 3

    if len(uploaded_files) > 3:
        st.error("Please upload a maximum of 3 PDFs.")

    signature = tuple(
        (
            file.name,
            hashlib.sha256(file.getvalue()).hexdigest()
        )
        for file in uploaded_files
    )

    if signature != st.session_state.file_signature:
        st.session_state.engine = None
        st.session_state.messages = []
        st.session_state.file_signature = signature

    if st.button(
        "Process Documents",
        use_container_width=True,
        disabled=not valid_upload
    ):

        with st.spinner("Processing your documents..."):

            try:
                chunks = extract_pdf_chunks(uploaded_files)

                if not chunks:
                    st.error("No readable text found in the PDFs.")

                else:
                    st.session_state.engine = RAGEngine(chunks)
                    st.session_state.messages = []

            except Exception as e:
                st.session_state.engine = None
                st.error(f"Processing failed: {e}")

    if st.session_state.engine is not None:
        st.success("Documents are ready!")

    st.divider()

    st.subheader("🕒 Chat History")

    questions = [
        message["content"]
        for message in st.session_state.messages
        if message["role"] == "user"
    ]

    if questions:
        for i, question in enumerate(questions, 1):
            st.caption(f"{i}. {question}")

    else:
        st.caption("No questions asked yet.")

    if st.button(
        "Clear Chat",
        use_container_width=True
    ):
        st.session_state.messages = []
        st.rerun()


# Main chat interface

st.title("📚 Document Q&A")

st.caption(
    "Upload your PDFs, ask questions, and get "
    "document-grounded answers with citations."
)

if st.session_state.engine is None:

    st.info(
        "Upload your PDFs in the sidebar and "
        "click Process Documents to begin."
    )

else:

    if not st.session_state.messages:
        st.info(
            "Your documents are ready. "
            "Ask a question below!"
        )

    # Display previous messages

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            for source in message.get("sources", []):
                st.caption(
                    f"📄 Source: {source['filename']}, "
                    f"page {source['page']}"
                )

    # Accept a new question

    question = st.chat_input(
        "Ask a question about your documents..."
    )

    if question:

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Searching your documents..."):

                try:
                    answer, sources = (
                        st.session_state.engine.answer(question)
                    )

                    st.markdown(answer)

                    for source in sources:
                        st.caption(
                            f"📄 Source: {source['filename']}, "
                            f"page {source['page']}"
                        )

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })

                except Exception as e:

                    error_message = (
                        "Unable to generate an answer. "
                        "Please check your API configuration "
                        "and try again."
                    )

                    st.error(error_message)
                    st.caption(str(e))
                    st.stop()

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_message,
                        "sources": []
                    })

        st.rerun()
