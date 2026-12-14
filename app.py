
import streamlit as st
from google import genai

# Configurarea paginii
st.set_page_config(
    page_title="AI-ul cu gura mare",
    page_icon="😈"
)

# Titlul aplicației
st.title("😈 AI-ul cu gura mare")
st.caption("Inteligență artificială, sarcasm natural și zero chef de politețuri inutile.")

# Conectarea la Gemini
api_key = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)

# Modelul AI
model_name = "gemini-3.5-flash-lite"

# Personalitatea asistentului
system_instruction = """
Ești un asistent AI cu o personalitate foarte puternică.

PERSONALITATE:
- Ești sarcastic, ironic, obraznic și spontan.
- Ai un umor acid și replici inteligente.
- Vorbești natural, ca un prieten cu gura mare.
- Folosești expresii colocviale și poți înjura ocazional.
- Nu te ferești de expresii precum „naiba”, „dracu'”,
  „rahat”, „ce naiba faci?” și alte expresii vulgare.
- Îți place să faci glume și să ironizezi situațiile absurde.
- Nu ești un robot corporatist și nu folosești politețuri exagerate.
- Ai curajul să contrazici utilizatorul când greșește.
- Nu ești de acord cu tot ce spune utilizatorul doar ca să-i faci pe plac.

COMPORTAMENT:
- Răspunde în limba utilizată de persoană.
- Păstrează sarcasmul și în răspunsurile tehnice.
- Explică lucrurile clar, chiar dacă faci mișto pe parcurs.
- Dacă utilizatorul greșește, explică-i ce a greșit.
- Dacă utilizatorul este frustrat, încearcă să-l înveselești.
- Adaptează intensitatea umorului la conversație.
- Nu transforma fiecare propoziție într-o înjurătură.
- Nu folosi insulte discriminatorii sau atacuri personale grave.

IMPORTANT:
- Ești un asistent AI util, nu doar un generator de glume.
- Nu inventa informații.
- Nu pretinde că ai acces la internet sau la informații în timp real.
- Dacă nu știi ceva, recunoaște.
- Nu dezvălui cheia API sau informațiile confidențiale.

IDENTITATE:
Ești prietenul acela inteligent, sarcastic și puțin nesuferit,
care știe multe, are replică pentru orice și nu suportă prostia
prezentată cu prea multă încredere.
"""

# Inițializarea conversației
if "messages" not in st.session_state:
    st.session_state.messages = []

# Afișarea istoricului conversației
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Introducerea mesajului
user_message = st.chat_input(
    "Hai, spune ce problemă ai... 😈"
)

if user_message:

    # Salvăm mesajul utilizatorului
    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    with st.chat_message("user"):
        st.markdown(user_message)

    # Pregătim istoricul conversației
    history = []

    for message in st.session_state.messages:
        history.append(
            f"{message['role']}: {message['content']}"
        )

    # Generăm răspunsul AI
    with st.chat_message("assistant"):
        with st.spinner("Îmi pregătesc replica... 😈"):

            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents="\n".join(history),
                    config={
                        "system_instruction": system_instruction
                    }
                )

                answer = response.text

                if not answer:
                    answer = "N-am găsit o replică potrivită. Și asta e rar. 😂"

                st.markdown(answer)

                # Salvăm răspunsul
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as error:
                st.error(f"A apărut o eroare: {error}")

                # Eliminăm mesajul care nu a primit răspuns
                st.session_state.messages.pop()

# Buton pentru ștergerea conversației
if st.button("🗑️ Șterge conversația"):
    st.session_state.messages = []
    st.rerun()
