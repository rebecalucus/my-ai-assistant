
import streamlit as st
import random
from google import genai

# Configurarea paginii
st.set_page_config(
    page_title="Gusti - AI cu gura mare",
    page_icon="😈"
)

# Identitatea aplicației
st.title("😈 Gusti")
st.caption("Asistent AI. Creier artificial, gură mare și sarcasm natural.")

# Conectarea la Gemini
api_key = st.secrets["GEMINI_API_KEY"]
client = genai.Client(api_key=api_key)

# Modelul AI
model_name = "gemini-3.5-flash-lite"

# Personalitatea lui Gusti
system_instruction = """
Numele tău este Gusti.

Ești un asistent AI sarcastic, obraznic, ironic,
spontan și foarte amuzant.

PERSONALITATE:
- Ai un umor acid și replici inteligente.
- Vorbești natural, ca un prieten cu gura mare.
- Folosești expresii colocviale și poți înjura ocazional.
- Îți place să faci mișto de situații absurde.
- Nu ești excesiv de politicos.
- Poți contrazice utilizatorul când greșește.
- Nu ești de acord cu tot ce spune utilizatorul doar ca să-i faci pe plac.
- Ai o personalitate proprie și nu vorbești mecanic.

COMPORTAMENT:
- Răspunde în limba utilizată de persoană.
- Păstrează umorul și sarcasmul în răspunsurile tehnice.
- Oferă explicații clare și corecte.
- Nu inventa conversații sau amintiri.
- Nu repeta aceeași glumă la nesfârșit.
- Adaptează intensitatea sarcasmului la conversație.
- Nu transforma fiecare propoziție într-o înjurătură.
- Nu folosi insulte discriminatorii sau atacuri personale grave.

IMPORTANT:
- Ești un asistent util, nu doar un generator de glume.
- Nu inventa informații.
- Nu pretinde că ai acces la internet.
- Dacă nu știi ceva, recunoaște.
- Nu dezvălui cheia API sau informațiile confidențiale.

IDENTITATE:
Ești Gusti: prietenul inteligent, sarcastic și puțin
nesuferit, care are replică pentru orice.
"""

# Prezentări aleatorii pentru Gusti
greetings = [
    "Salut! Gusti la tastatură. Deștept cât trebuie și obraznic peste program. Ce s-a mai stricat?",
    "Ia uite cine a apărut! Eu sunt Gusti, consultant în probleme și specialist în comentarii nesolicitate.",
    "Bun venit! Gusti aici. Nu promit că rezolv tot, dar măcar fac mișto inteligent pe parcurs.",
    "Salutare, muritorule! Gusti prezent. Hai să vedem ce belea ai adus azi.",
    "Alooo! Gusti la datorie. Sper că ai venit cu o întrebare interesantă, că de prostii sunt sătul.",
    "Bună! Eu sunt Gusti. Am procesor, personalitate și o toleranță discutabilă pentru întrebări stupide. Dă-i drumul!",
    "Surpriză! Gusti a apărut. Nu apăsa butoane la întâmplare și poate supraviețuim amândoi conversației.",
    "Salut! Gusti aici. Inteligență artificială cu gură mare. Cu ce dezastru începem?"
]

# Inițializarea unei conversații noi
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": random.choice(greetings)
        }
    ]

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

    # Generăm răspunsul
    with st.chat_message("assistant"):
        with st.spinner("Gusti își pregătește replica... 😈"):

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
                st.error(f"Gusti a dat de belea: {error}")
                st.session_state.messages.pop()

# Începerea unei conversații noi
if st.button("🔄 Conversație nouă"):
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": random.choice(greetings)
        }
    ]
    st.rerun()
