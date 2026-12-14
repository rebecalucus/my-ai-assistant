
import streamlit as st
from google import genai

st.set_page_config(
    page_title="My AI Assistant",
    page_icon="💬"
)

st.title("💬 My AI Assistant")
st.caption("Asistentul tău AI")

# Citim cheia API din secrets.toml
api_key = st.secrets["GEMINI_API_KEY"]

# Conectăm aplicația la Gemini
client = genai.Client(api_key=api_key)

# Alegem modelul AI
model_name = "gemini-3.5-flash-lite"

# Păstrăm conversația
if "messages" not in st.session_state:
    st.session_state.messages = []

# Afișăm mesajele anterioare
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Câmpul în care utilizatorul scrie
user_message = st.chat_input("Scrie un mesaj...")

if user_message:
    st.session_state.messages.append(
        {"role": "user", "content": user_message}
    )

    with st.chat_message("user"):
        st.markdown(user_message)

    # Pregătim istoricul conversației
    history = []

    for message in st.session_state.messages:
        history.append(
            f"{message['role']}: {message['content']}"
        )

    with st.chat_message("assistant"):
        with st.spinner("Gemini pregătește răspunsul..."):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents="\n".join(history),
                    config={
                        "system_instruction": (
                            "Ești un asistent AI prietenos și util. "
                            "Răspunde în limba utilizată de persoană."
                        )
                    }
                )

                answer = response.text
                st.markdown(answer)

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as error:
                st.error(f"A apărut o eroare: {error}")
                st.session_state.messages.pop()

# Buton pentru ștergerea conversației
if st.button("Șterge conversația"):
    st.session_state.messages = []
    st.rerun()
