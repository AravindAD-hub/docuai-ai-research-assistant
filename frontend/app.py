from pathlib import Path
import os

from dotenv import load_dotenv
import requests
import streamlit as st

st.set_page_config(
    page_title="DOCUAI",
    page_icon="📄",
    layout="wide",
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)


def get_api_url() -> str:
    try:
        api_url = st.secrets["API_URL"]
    except (KeyError, FileNotFoundError):
        api_url = os.getenv("API_URL", "http://127.0.0.1:8020")
    return str(api_url).rstrip("/")


API_URL = get_api_url()
print("DOCUAI BACKEND URL:", API_URL, flush=True)
st.title("DOCUAI STARTUP TEST")
st.markdown(
    """
    <style>
    :root {
        --background: #0B0C10;
        --sidebar-background: #111218;
        --surface: #151720;
        --surface-elevated: #1B1D28;
        --surface-hover: #242633;
        --answer-background: #1B2030;
        --input-background: #202330;
        --border: #303343;
        --border-strong: #414357;
        --text-primary: #F4F4F5;
        --text-secondary: #A1A1AA;
        --text-muted: #858591;
        --accent: #A78BFA;
        --accent-hover: #B79BFF;
        --accent-secondary: #818CF8;
        --success: #34D399;
        --warning: #FBBF24;
        --error: #F87171;
    }

    html, body, .stApp,
    [data-testid="stAppViewContainer"],
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"] {
        background: var(--background) !important;
        color: var(--text-primary) !important;
    }

    .block-container {padding-top: 2rem; padding-bottom: 2rem;}
    [data-testid="stHeader"] {background: transparent !important;}
    [data-testid="stSidebar"] {
        background: var(--sidebar-background) !important;
        border-right: 1px solid var(--border);
    }
    [data-testid="stSidebar"] * {
        color: var(--text-primary);
    }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: var(--text-secondary);
    }

    h1, h2, h3, h4, h5, h6,
    p, label, span, li, td, th {
        color: var(--text-primary);
    }
    .stCaption, [data-testid="stCaptionContainer"], small {
        color: var(--text-secondary) !important;
    }
    a {color: var(--accent) !important;}

    [data-testid="stButton"] button,
    [data-testid="stFormSubmitButton"] button,
    [data-testid="stPageLink"] a {
        background: var(--surface-elevated) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border) !important;
        border-radius: 10px !important;
        box-shadow: none !important;
        transition: background 150ms ease, border-color 150ms ease,
                    color 150ms ease, transform 150ms ease;
    }
    [data-testid="stButton"] button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
        background: var(--surface-hover) !important;
        border-color: var(--accent) !important;
        color: var(--text-primary) !important;
    }
    [data-testid="stButton"] button[kind="primary"],
    [data-testid="stFormSubmitButton"] button[kind="primary"] {
        background: var(--accent) !important;
        border-color: var(--accent) !important;
        color: #171321 !important;
        font-weight: 600 !important;
    }
    [data-testid="stButton"] button[kind="primary"]:hover,
    [data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
        background: var(--accent-hover) !important;
        border-color: var(--accent-hover) !important;
    }
    [data-testid="stFormSubmitButton"] button[kind="secondary"] {
        background: #20212C !important;
        color: var(--text-primary) !important;
        border: 1px solid #414253 !important;
    }
    [data-testid="stFormSubmitButton"] button[kind="secondary"]:hover {
        background: var(--surface-hover) !important;
        border-color: var(--accent) !important;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {
        background: var(--surface-elevated) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border-strong) !important;
        border-radius: 9px !important;
        caret-color: var(--accent);
    }
    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stTextArea"] textarea::placeholder {
        color: var(--text-muted) !important;
        opacity: 1;
    }
    [data-testid="stTextInput"] input:focus,
    [data-testid="stTextArea"] textarea:focus {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 1px var(--accent) !important;
    }
    [data-testid="stTextInput"] label,
    [data-testid="stTextArea"] label {
        color: var(--text-primary) !important;
        font-weight: 500;
    }
    [data-testid="stTextInput"] button {
        color: var(--text-secondary) !important;
        background: transparent !important;
        border: 0 !important;
    }

    [data-testid="stForm"] {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 16px !important;
        padding: 24px !important;
    }

    [data-testid="stSegmentedControl"] button,
    [data-testid="stSegmentedControl"] [role="button"] {
        background: var(--surface-elevated) !important;
        color: var(--text-secondary) !important;
        border: 1px solid var(--border) !important;
    }
    [data-testid="stSegmentedControl"] button[aria-pressed="true"],
    [data-testid="stSegmentedControl"] [role="button"][aria-pressed="true"] {
        background: rgba(167, 139, 250, 0.16) !important;
        color: var(--accent) !important;
        border-color: var(--accent) !important;
        box-shadow: inset 0 -2px 0 var(--accent);
    }

    [data-testid="stFileUploader"] {
        background: transparent !important;
    }
    [data-testid="stFileUploaderDropzone"] {
        background: var(--surface-elevated) !important;
        border: 1px dashed var(--border-strong) !important;
        color: var(--text-primary) !important;
        border-radius: 12px !important;
    }
    [data-testid="stFileUploaderDropzone"]:hover,
    [data-testid="stFileUploaderDropzone"][aria-dragging="true"] {
        border-color: var(--accent) !important;
        background: rgba(167, 139, 250, 0.08) !important;
    }
    [data-testid="stFileUploader"] button,
    [data-testid="stFileUploader"] [role="button"] {
        background: var(--surface) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border-strong) !important;
    }
    [data-testid="stFileUploader"] button:hover {
        border-color: var(--accent) !important;
    }
    [data-testid="stFileUploaderDropzone"] small,
    [data-testid="stFileUploaderDropzone"] span {
        color: var(--text-secondary) !important;
    }

    [data-testid="stChatInput"],
    [data-testid="stChatInput"] > div,
    [data-testid="stChatInput"] textarea {
        background: var(--surface-elevated) !important;
    }
    [data-testid="stChatInput"] {
        border: 1px solid var(--border-strong) !important;
        border-radius: 14px !important;
        box-shadow: none !important;
    }
    [data-testid="stChatInput"]:focus-within {
        border-color: var(--accent) !important;
        box-shadow: 0 0 0 1px var(--accent) !important;
    }
    [data-testid="stChatInput"] textarea {
        color: var(--text-primary) !important;
        caret-color: var(--accent);
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #9293A1 !important;
    }
    [data-testid="stChatInput"] button {
        background: var(--accent) !important;
        color: #171321 !important;
        border: 0 !important;
    }

    [data-testid="stChatMessage"] {
        background: var(--answer-background) !important;
        border: 1px solid #30364A !important;
        border-radius: 14px !important;
        padding: 16px !important;
        margin: 8px 0 16px !important;
        color: var(--text-primary) !important;
    }
    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] td,
    [data-testid="stChatMessage"] th {
        color: var(--text-primary) !important;
        line-height: 1.65;
    }
    [data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
        background: #252736 !important;
        border-color: #343748 !important;
    }
    [data-testid="stChatMessage"] table {
        background: var(--surface-elevated) !important;
        border-collapse: collapse;
    }
    [data-testid="stChatMessage"] th,
    [data-testid="stChatMessage"] td {
        border: 1px solid var(--border) !important;
    }
    [data-testid="stChatMessage"] code,
    [data-testid="stCodeBlock"] {
        background: #111318 !important;
        color: #E4E4EB !important;
    }
    [data-testid="stAlert"],
    [data-testid="stNotification"],
    [data-testid="stDialog"],
    [role="dialog"],
    [data-testid="stPopoverBody"],
    [data-testid="stMenu"] {
        background: var(--surface-elevated) !important;
        color: var(--text-primary) !important;
        border: 1px solid var(--border) !important;
    }
    [data-testid="stAlert"] p,
    [data-testid="stAlert"] span,
    [data-testid="stNotification"] p {
        color: var(--text-primary) !important;
    }
    [data-baseweb="select"] > div,
    [data-baseweb="popover"] {
        background: var(--surface-elevated) !important;
        color: var(--text-primary) !important;
        border-color: var(--border-strong) !important;
    }
    [data-baseweb="menu"] {
        background: var(--surface-elevated) !important;
        color: var(--text-primary) !important;
    }
    [role="option"] {
        color: var(--text-primary) !important;
    }
    [role="option"]:hover,
    [aria-selected="true"] {
        background: var(--surface-hover) !important;
    }
    ::selection {
        background: rgba(167, 139, 250, 0.35);
        color: var(--text-primary);
    }
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    ::-webkit-scrollbar-track {
        background: var(--background);
    }
    ::-webkit-scrollbar-thumb {
        background: #343748;
        border: 2px solid var(--background);
        border-radius: 10px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #414357;
    }
    .source-card {
        border-left: 3px solid var(--accent) !important;
        background: #151824 !important;
        color: #D4D4DC !important;
        border: 1px solid #30364A;
        border-left-width: 3px;
        padding: 0.75rem 1rem;
        margin: 0.5rem 0;
        border-radius: 8px;
    }
    .source-card strong {
        color: #C4B5FD !important;
    }
    .auth-shell {
        min-height: 82vh;
        display: grid;
        grid-template-columns: 1.12fr 0.88fr;
        gap: 48px;
        align-items: center;
    }
    .auth-brand {
        color: var(--text-primary);
        font-size: 26px;
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    .auth-headline {
        max-width: 620px;
        font-size: clamp(44px, 5vw, 72px);
        line-height: 1.02;
        letter-spacing: -0.045em;
        font-weight: 700;
        margin: 72px 0 20px;
    }
    .auth-accent {color: #A78BFA;}
    .auth-description {
        max-width: 560px;
        color: var(--text-secondary);
        font-size: 18px;
        line-height: 1.65;
    }
    .auth-card {
        width: 100%;
        max-width: 430px;
        justify-self: end;
        padding: 36px;
        border: 1px solid var(--border);
        border-radius: 18px;
        background: var(--surface);
        box-shadow: 0 24px 80px rgba(0, 0, 0, 0.32);
    }
    .auth-card h2 {
        margin: 0 0 8px;
        font-size: 28px;
    }
    .auth-card p {color: var(--text-secondary); margin-bottom: 24px;}
    @media (max-width: 900px) {
        .auth-shell {grid-template-columns: 1fr;}
        .auth-headline {margin-top: 40px; font-size: 44px;}
        .auth-card {max-width: none; justify-self: stretch;}
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def auth_headers():
    token = st.session_state.get("auth_token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def api_get(path: str):
    return requests.get(
        f"{API_URL}{path}",
        headers=auth_headers(),
        timeout=15,
    )


def api_delete(path: str):
    return requests.delete(
        f"{API_URL}{path}",
        headers=auth_headers(),
        timeout=15,
    )


if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "auth_token" not in st.session_state:
    st.session_state.auth_token = None
if "auth_user" not in st.session_state:
    st.session_state.auth_user = None
if "auth_mode" not in st.session_state:
    st.session_state.auth_mode = "Sign in"

if not st.session_state.auth_token:
    left, right = st.columns([1.12, 0.88], gap="large")
    with left:
        st.markdown('<div class="auth-brand">DOCUAI</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="auth-headline">Your PDFs have a lot to say.<br>'
            '<span class="auth-accent">Start asking.</span></div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="auth-description">Turn lengthy documents into intelligent '
            "conversations. Upload PDFs, ask questions, and get answers backed "
            "by your sources.</div>",
            unsafe_allow_html=True,
        )
        st.write("")
        b1, b2, b3 = st.columns(3)
        b1.caption("Search across documents")
        b2.caption("Understand faster")
        b3.caption("Evidence-backed answers")

    with right:
        st.markdown(
            '<div class="auth-card"><h2>Welcome to DocuAI</h2>'
            "<p>Your intelligent document research workspace.</p></div>",
            unsafe_allow_html=True,
        )
        auth_mode = st.segmented_control(
            "Account",
            ["Sign in", "Create account"],
            default=st.session_state.auth_mode,
            label_visibility="collapsed",
        )
        st.session_state.auth_mode = auth_mode

        if auth_mode == "Sign in":
            with st.form("sign_in_form", clear_on_submit=False):
                email = st.text_input("Email address", placeholder="you@example.com")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button(
                    "Sign in",
                    type="secondary",
                    use_container_width=True,
                )
            if submitted:
                if not email.strip() or not password:
                    st.error("Enter your email and password.")
                else:
                    try:
                        response = requests.post(
                            f"{API_URL}/auth/login",
                            json={"email": email.strip(), "password": password},
                            timeout=15,
                        )
                        if response.ok:
                            data = response.json()
                            st.session_state.auth_token = data["access_token"]
                            st.session_state.auth_user = data["user"]
                            st.rerun()
                        else:
                            st.error(response.json().get("detail", "Sign-in failed."))
                    except requests.RequestException:
                        st.error("The authentication service is unavailable.")
        else:
            with st.form("register_form", clear_on_submit=False):
                full_name = st.text_input("Full name", placeholder="Alex Morgan")
                email = st.text_input("Email address", placeholder="you@example.com")
                password = st.text_input("Password", type="password")
                confirm_password = st.text_input("Confirm password", type="password")
                submitted = st.form_submit_button(
                    "Create account",
                    type="primary",
                    use_container_width=True,
                )
            if submitted:
                if not full_name.strip():
                    st.error("Full name is required.")
                elif "@" not in email or "." not in email:
                    st.error("Enter a valid email address.")
                elif len(password) < 8:
                    st.error("Password must be at least 8 characters.")
                elif password != confirm_password:
                    st.error("Passwords do not match.")
                else:
                    try:
                        response = requests.post(
                            f"{API_URL}/auth/register",
                            json={
                                "full_name": full_name.strip(),
                                "email": email.strip(),
                                "password": password,
                            },
                            timeout=15,
                        )
                        if response.ok:
                            data = response.json()
                            st.session_state.auth_token = data["access_token"]
                            st.session_state.auth_user = data["user"]
                            st.rerun()
                        else:
                            st.error(
                                response.json().get("detail", "Registration failed.")
                            )
                    except requests.RequestException:
                        st.error("The authentication service is unavailable.")

        st.caption("Secure document research · Built for curious minds")
    st.stop()

with st.sidebar:
    st.title("Research Library")
    if st.session_state.auth_user:
        st.caption(st.session_state.auth_user["email"])
    if st.button("Sign out", use_container_width=True):
        try:
            requests.post(
                f"{API_URL}/auth/logout",
                headers=auth_headers(),
                timeout=15,
            )
        except requests.RequestException:
            pass
        st.session_state.auth_token = None
        st.session_state.auth_user = None
        st.session_state.conversation_id = None
        st.session_state.messages = []
        st.rerun()

    if st.button("New workspace", use_container_width=True):
        st.session_state.conversation_id = None
        st.session_state.messages = []
        st.rerun()

    uploaded = st.file_uploader(
        "Upload a PDF",
        type=["pdf"],
        accept_multiple_files=False,
    )
    if uploaded is not None:
        if st.button("Process document", use_container_width=True):
            with st.spinner("Uploading and starting processing..."):
                response = requests.post(
                    f"{API_URL}/documents/upload",
                    files={
                        "file": (uploaded.name, uploaded.getvalue(), "application/pdf")
                    },
                    headers=auth_headers(),
                    timeout=30,
                )
            if response.ok:
                st.success(f"Uploaded {uploaded.name}")
            else:
                st.error(response.json().get("detail", "Upload failed"))
            st.rerun()

    st.subheader("Documents")
    try:
        response = api_get("/documents")
        documents = response.json().get("documents", []) if response.ok else []
    except requests.RequestException:
        documents = []
        st.error("Backend is unavailable.")

    selected_ids = []
    for document in documents:
        col1, col2 = st.columns([4, 1])
        with col1:
            status = document["status"]
            st.markdown(f"**{document['filename']}**")
            if status == "indexed":
                st.caption(f"Indexed · {document['chunk_count']} chunks")
                selected_ids.append(document["document_id"])
            elif status == "processing":
                st.caption("Processing...")
            else:
                st.caption(f"Failed · {document.get('error_message', '')}")
        with col2:
            if st.button(
                "×", key=f"delete-{document['document_id']}", help="Delete document"
            ):
                deleted = api_delete(f"/documents/{document['document_id']}")
                if deleted.ok:
                    st.rerun()
                else:
                    st.error("Could not delete document")

    if documents:
        st.caption("Chat searches indexed documents.")

st.title("AI PDF Research Assistant")

if not st.session_state.messages:
    st.markdown("Ask a question grounded in your uploaded documents.")
    suggestions = [
        "Summarize this document.",
        "What methodology was used?",
        "What are the main findings?",
        "What limitations are mentioned?",
    ]
    cols = st.columns(2)
    for index, suggestion in enumerate(suggestions):
        if cols[index % 2].button(suggestion, use_container_width=True):
            st.session_state.pending_question = suggestion

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and message.get("sources"):
            st.markdown("**Sources**")
            for source in message["sources"]:
                st.markdown(
                    f"<div class='source-card'><strong>{source['filename']}</strong>"
                    f" · Page {source['page']}<br>{source['excerpt']}</div>",
                    unsafe_allow_html=True,
                )

question = st.session_state.pop("pending_question", None)
typed_question = st.chat_input("Ask about the documents...")
question = typed_question or question

if question:
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        with st.spinner("Retrieving passages and generating answer..."):
            try:
                response = requests.post(
                    f"{API_URL}/chat",
                    json={
                        "question": question,
                        "document_ids": selected_ids,
                        "conversation_id": st.session_state.conversation_id,
                    },
                    headers=auth_headers(),
                    timeout=90,
                )
                if not response.ok:
                    st.error(
                        response.json().get("detail", "Could not answer the question")
                    )
                else:
                    data = response.json()
                    st.session_state.conversation_id = data["conversation_id"]
                    st.markdown(data["answer"])
                    if data["sources"]:
                        st.markdown("**Sources**")
                        for source in data["sources"]:
                            st.markdown(
                                f"<div class='source-card'><strong>{source['filename']}</strong>"
                                f" · Page {source['page']}<br>{source['excerpt']}</div>",
                                unsafe_allow_html=True,
                            )
                    st.session_state.messages.append(
                        {
                            "role": "assistant",
                            "content": data["answer"],
                            "sources": data["sources"],
                        }
                    )
            except requests.RequestException:
                st.error("The backend is unavailable. Please retry.")
