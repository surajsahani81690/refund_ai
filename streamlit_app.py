import streamlit as st

from src.database_code import authenticate, init_db


st.set_page_config(
    page_title="Refund AI | Sign in",
    page_icon="💸",
    layout="centered",
)

init_db()

st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(ellipse at 50% 0%, #e6edff 0%, transparent 48%),
            #f7f8fc;
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    .block-container {
        max-width: 480px;
        padding-top: 9vh;
        padding-bottom: 3rem;
    }
    .brand {
        color: #4656d9;
        font-size: 0.8rem;
        font-weight: 700;
        letter-spacing: 0.14em;
        margin-bottom: 0.5rem;
        text-transform: uppercase;
    }
    h1 {
        color: #172033;
        font-size: 2.35rem !important;
        letter-spacing: -0.045em;
        margin-bottom: 0.35rem !important;
    }
    [data-testid="stForm"] {
        background: #ffffff;
        border: 1px solid #e8eaf2;
        border-radius: 18px;
        box-shadow: 0 18px 50px rgba(27, 39, 80, 0.08);
        padding: 1.5rem;
    }
    [data-testid="stFormSubmitButton"] button {
        background: #4656d9;
        border: 0;
        color: #ffffff;
        font-weight: 600;
        min-height: 2.8rem;
    }
    [data-testid="stFormSubmitButton"] button:hover {
        background: #3545c4;
        border: 0;
        color: #ffffff;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="brand">Refund AI · Client portal</div>', unsafe_allow_html=True)
st.title("Welcome back")

if st.session_state.get("authenticated", False):
    username = st.session_state["username"]
    st.success(f"Welcome, {username}.")
    if st.button("Sign out", use_container_width=True):
        st.session_state.pop("authenticated", None)
        st.session_state.pop("username", None)
        st.rerun()

    from src.graph import graph

    st.subheader("Refund assistant")
    chat_key = f"chat_messages:{username}"
    if chat_key not in st.session_state:
        st.session_state[chat_key] = []

    for message in st.session_state[chat_key]:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    prompt = st.chat_input("How can I help with your order?")
    if prompt:
        st.session_state[chat_key].append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)

        result = graph.invoke(
            {"user_id": username, "query": prompt},
            config={"configurable": {"thread_id": f"refund-ai:{username}"}},
        )
        answer = result["messages"][-1].content
        st.session_state[chat_key].append(
            {"role": "assistant", "content": answer}
        )
        with st.chat_message("assistant"):
            st.write(answer)
else:
    st.write("Sign in to continue to your refund workspace.")
    with st.form("sign_in"):
        st.subheader("Sign in")
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your password",
        )
        submitted = st.form_submit_button("Continue", use_container_width=True)

    if submitted:
        if not username.strip() or not password:
            st.error("Enter your username and password to continue.")
        elif authenticate(username.strip(), password):
            st.session_state["authenticated"] = True
            st.session_state["username"] = username.strip()
            st.rerun()
        else:
            st.error("Invalid username or password.")
