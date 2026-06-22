from auth import register_user, login_user
import streamlit as st
import fitz
import sqlite3
import google.generativeai as genai

# -------------------------------
# SESSION STATE
# -------------------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user_id" not in st.session_state:
    st.session_state.user_id = None

if "username" not in st.session_state:
    st.session_state.username = ""

# -------------------------------
# GEMINI API
# -------------------------------

from dotenv import load_dotenv
import os

load_dotenv()

genai.configure(
    api_key=os.getenv("GEMINI_API_KEY")
)

# -------------------------------
# PAGE CONFIG
# -------------------------------

st.set_page_config(
    page_title="AI Document Assistant",
    page_icon="🤖",
    layout="wide"
)

# -------------------------------
# CUSTOM CSS
# -------------------------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #0f172a,
        #1e293b,
        #312e81
    );
}

.main-title {
    text-align:center;
    color:white;
    font-size:50px;
    font-weight:bold;
}

.sub-title{
    text-align:center;
    color:#cbd5e1;
    font-size:18px;
}

.answer-box{
    background:white;
    padding:20px;
    border-radius:15px;
    color:black;
    font-size:18px;
}

</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>

.auth-container{
    display:flex;
    justify-content:center;
    margin-top:80px;
}

.auth-card{
    width:500px;
    padding:35px;
    border-radius:20px;
    background:rgba(255,255,255,0.08);
    backdrop-filter:blur(10px);
    box-shadow:0px 0px 20px rgba(0,0,0,0.3);
}

.auth-title{
    text-align:center;
    color:white;
    font-size:40px;
    font-weight:bold;
    margin-bottom:10px;
}

.auth-subtitle{
    text-align:center;
    color:#cbd5e1;
    margin-bottom:25px;
}

</style>
""", unsafe_allow_html=True)

# -------------------------------
# AUTHENTICATION GATE
# -------------------------------

if not st.session_state.logged_in:

    st.markdown(
        """
        <div class="auth-title">
            🤖 AI Document Assistant
        </div>

        <div class="auth-subtitle">
            Upload PDFs • Ask Questions • Compare Documents
        </div>
        """,
        unsafe_allow_html=True
    )

    tab1, tab2 = st.tabs(["🔐 Login", "📝 Register"])

    with tab1:

        email = st.text_input(
            "Email",
            key="login_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Login"):

            user = login_user(
                email,
                password
            )

            if user:

                st.session_state.logged_in = True
                st.session_state.user_id = user[0]
                st.session_state.username = user[1]

                st.rerun()

            else:
                st.error("Invalid Credentials")

    with tab2:

        username = st.text_input(
            "Username",
            key="register_username"
        )

        email = st.text_input(
            "Email",
            key="register_email"
        )

        password = st.text_input(
            "Password",
            type="password",
            key="register_password"
        )

        if st.button("Create Account"):

            success = register_user(
                username,
                email,
                password
            )

            if success:
                st.success("Account Created Successfully")
            else:
                st.error("Email Already Exists")

    st.stop()

# -------------------------------
# SIDEBAR
# -------------------------------

st.sidebar.title("📂 Navigation")

st.sidebar.success(
    f"Welcome {st.session_state.username}"
)

if st.sidebar.button("🚪 Logout"):

    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = ""

    st.rerun()

page = st.sidebar.radio(
    "Choose Page",
    [
        "Ask Questions",
        "Document History",
        "Chat History"
    ]
)

# -------------------------------
# DOCUMENT HISTORY
# -------------------------------

if page == "Document History":

    st.title("📄 Uploaded Documents")

    conn = sqlite3.connect("document_ai.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, filename, upload_time
        FROM documents
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (st.session_state.user_id,)
    )

    docs = cursor.fetchall()

    if docs:

        for doc in docs:

            st.info(
                f"""
                ID: {doc[0]}

                File Name: {doc[1]}

                Uploaded At: {doc[2]}
                """
            )

    else:
        st.warning("No documents uploaded yet.")

    conn.close()

    st.stop()

# -------------------------------
# CHAT HISTORY
# -------------------------------

if page == "Chat History":

    st.title("💬 Chat History")

    conn = sqlite3.connect("document_ai.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT filename,
               question,
               answer,
               chat_time
        FROM chat_history
        WHERE user_id=?
        ORDER BY id DESC
        """,
        (st.session_state.user_id,)
    )

    chats = cursor.fetchall()

    if chats:

        for chat in chats:

            with st.expander(chat[1]):

                st.write("📄 File:", chat[0])
                st.write("❓ Question:", chat[1])
                st.write("🤖 Answer:", chat[2])
                st.write("🕒 Time:", chat[3])

    else:
        st.warning("No chat history found.")

    conn.close()

    st.stop()

# -------------------------------
# MAIN PAGE
# -------------------------------

st.markdown(
    '<h1 class="main-title">🤖 AI Document Assistant</h1>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="sub-title">Upload a PDF and ask questions instantly</p>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "📄 Upload PDF",
    type=["pdf"]
)

question = st.text_input(
    "❓ Ask a question"
)

# -------------------------------
# SUBMIT BUTTON
# -------------------------------

if st.button("🚀 Get Answer"):

    if uploaded_file is None:
        st.error("Please upload a PDF")

    elif question.strip() == "":
        st.error("Please enter a question")

    else:

        with st.spinner("Reading document..."):

            pdf = fitz.open(
                stream=uploaded_file.read(),
                filetype="pdf"
            )

            text = ""

            for page in pdf:
                text += page.get_text()

            pdf.close()

        # -------------------
        # SAVE DOCUMENT
        # -------------------

        conn = sqlite3.connect("document_ai.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO documents(
            user_id,
            filename,
            content
        )
        VALUES (?, ?, ?)
        """,
        (
            st.session_state.user_id,
            uploaded_file.name,
            text
        ))

        conn.commit()
        conn.close()

        # -------------------
        # CONTEXT
        # -------------------

        context = text[:15000]

        prompt = f"""
        You are an AI assistant.

        Use ONLY the provided document.

        Document:

        {context}

        Question:

        {question}
        """

        with st.spinner("Generating answer..."):

            model = genai.GenerativeModel(
                "gemini-2.5-flash"
            )

            response = model.generate_content(
                prompt
            )

            answer = response.text

        # -------------------
        # SAVE CHAT
        # -------------------

        conn = sqlite3.connect("document_ai.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO chat_history(
            user_id,
            filename,
            question,
            answer
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            st.session_state.user_id,
            uploaded_file.name,
            question,
            answer
        ))

        conn.commit()
        conn.close()

        # -------------------
        # SHOW ANSWER
        # -------------------

        st.success("Answer Generated")

        st.markdown(
            f"""
            <div class="answer-box">
            {answer}
            </div>
            """,
            unsafe_allow_html=True
        )