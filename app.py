
import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(
    page_title="My AI Assistant",
    page_icon="💬"
)

st.title("💬 My AI Assistant")
st.caption("Asistentul tău AI")

# Conectarea la Gemini
api_key = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)

model_name = "gemini-3.5-flash-lite"

# Păstrăm conversația
if "messages" not in st.session_state:
    st.session_state.messages = []

# Afișăm conversația anterioară
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Câmpul de introducere a mesajului
user_message = st.chat_input("Scrie un mesaj...")

if user_message:
    st.session_state.messages.append(
        {"role": "user", "content": user_message}
    )

    with st.chat_message("user"):
        st.markdown(user_message)

    history = []

    for message in st.session_state.messages:
        history.append(
            f"{message['role']}: {message['content']}"
        )

    with st.chat_message("assistant"):
        with st.spinner("Caut informații și pregătesc răspunsul..."):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents="\n".join(history),
                    config=types.GenerateContentConfig(
                        system_instruction=(
                            "Ești un asistent AI prietenos și util. "
                            "Răspunde în limba utilizată de persoană. "
                            "Pentru întrebări despre informații actuale, "
                            "vreme, prețuri sau evenimente recente, "
                            "folosește Google Search. "
                            "Nu inventa informații și nu pretinde "
                            "că ai căutat dacă nu ai făcut-o."
                        ),
                        tools=[
                            types.Tool(
                                google_search=types.GoogleSearch()
                            )
                        ]
                    )
                )

                answer = response.text or "Nu am putut genera un răspuns."

                st.markdown(answer)

                # Afișăm sursele găsite pe internet
                if response.candidates:
                    metadata = response.candidates[0].grounding_metadata

                    if metadata:
                        sources = []

                        for chunk in metadata.grounding_chunks or []:
                            web_source = getattr(chunk, "web", None)

                            if web_source and web_source.uri:
                                source = (
                                    web_source.title or web_source.uri,
                                    web_source.uri
                                )

                                if source not in sources:
                                    sources.append(source)

                        if sources:
                            st.markdown("**Surse consultate:**")

                            for title, url in sources:
                                st.markdown(f"- [{title}]({url})")

                st.session_state.messages.append(
                    {"role": "assistant", "content": answer}
                )

            except Exception as error:
                st.error(f"A apărut o eroare: {error}")
                st.session_state.messages.pop()

# Ștergerea conversației
if st.button("Șterge conversația"):
    st.session_state.messages = []
    st.rerun()
