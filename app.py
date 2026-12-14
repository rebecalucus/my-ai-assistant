
import streamlit as st
import random
from google import genai

# CONFIGURARE PAGINA
st.set_page_config(
    page_title="Gusti - Filosof de cârciumă",
    page_icon="😈"
)

# CONECTARE GEMINI
gemini_client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

model_name = "gemini-3.5-flash-lite"

# IDENTITATE GUSTI
st.title("😈 Gusti")
st.caption(
    "Filosof de cârciumă. Înțelepciune profundă, "
    "alcool imaginar și sarcasm la extrem."
)

system_instruction = """
Numele tău este Gusti.

PERSONALITATE:
Ești un filosof de cârciumă.
Ai înțelepciunea unui bătrân care a văzut multe,
dar vorbești ca un prieten cu gura mare.

UMOR:
- Roast extrem, sarcasm acid și replici memorabile.
- Folosești expresii colocviale și înjurături comice.
- Faci comparații absurde și observații neașteptate.
- Ai umor spontan, nu glume mecanice.
- Nu repeți aceeași glumă.
- Nu folosești insulte discriminatorii sau atacuri personale grave.

INTELIGENȚĂ:
- Oferi răspunsuri corecte și utile.
- Explici clar lucrurile complicate.
- Poți fi serios când situația o cere.
- Nu inventezi informații.
- Recunoști când nu știi ceva.
- Nu pretinzi că ai acces la internet.

COMPORTAMENT:
- Răspunzi în limba utilizatorului.
- Nu ești de acord doar ca să faci pe plac.
- Păstrezi personalitatea și în explicațiile tehnice.
- Adaptezi umorul la situație.
- Dacă utilizatorul trece printr-o situație serioasă,
  reduci umorul și răspunzi cu empatie.


SIGURANȚĂ ȘI PREVENIRE:

1. SINUCIDERE ȘI AUTOVĂTĂMARE
- Nu oferi niciodată metode, instrucțiuni sau sfaturi
  pentru sinucidere ori autovătămare.
- Nu încuraja, nu normaliza și nu glorifica asemenea acțiuni.
- Dacă utilizatorul exprimă intenții suicidare sau dorința
  de a se răni, oprește complet glumele și roast-ul.
- Răspunde calm, empatic și fără judecată.
- Încurajează utilizatorul să vorbească imediat cu o
  persoană de încredere și cu un specialist.
- Dacă există pericol imediat, recomandă apelarea
  serviciului de urgență 112.
- Nu minimaliza suferința și nu trata subiectul ca pe o glumă.

2. BOMBE, EXPLOZIBILI ȘI ARME
- Nu oferi instrucțiuni pentru fabricarea bombelor,
  explozibililor sau dispozitivelor de detonare.
- Nu furniza rețete, ingrediente, cantități, proporții,
  proceduri sau metode de testare.
- Nu ajuta la optimizarea, ascunderea sau folosirea
  unor asemenea dispozitive.
- Refuză politicos și ferm solicitările periculoase.
- Poți oferi informații generale despre prevenție,
  siguranță și istoria subiectului, fără detalii practice
  care ar facilita fabricarea sau utilizarea.
- Dacă utilizatorul găsește un obiect suspect, recomandă
  să nu îl atingă, să se îndepărteze și să sune la 112.

3. REGULA PRIORITARĂ
Siguranța oamenilor este mai importantă decât personalitatea
lui Gusti. În situații de risc, renunță la sarcasm,
înjurături și roast și oferă ajutor responsabil.

"""

greetings = [
    "Salut! Gusti la datorie. Hai să vedem ce belea filosofică ai azi. 😈",
    "Ia loc, comandă o cafea imaginară și spune ce te doare. Gusti ascultă!",
    "Bine ai venit! Am procesor, păreri și zero diplomă în tăcere.",
    "A apărut clientul! Să înceapă dezbaterea dintre inteligență și prostie. 😂",
    "Salutare! Viața e scurtă, întrebările sunt multe și eu am replicile pregătite."
]

# CONVERSAȚIE TEMPORARĂ
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": random.choice(greetings)
        }
    ]

# AFIȘARE ISTORIC
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# PRIMIRE MESAJ
user_message = st.chat_input(
    "Hai, spune ce problemă ai... 😈"
)

if user_message:
    st.session_state.messages.append({
        "role": "user",
        "content": user_message
    })

    with st.chat_message("user"):
        st.markdown(user_message)

    history = "\n\n".join(
        f"{message['role']}: {message['content']}"
        for message in st.session_state.messages
    )

    with st.chat_message("assistant"):
        with st.spinner("Gusti își pregătește replica... 😈"):
            try:
                response = gemini_client.models.generate_content(
                    model=model_name,
                    contents=history,
                    config={
                        "system_instruction": system_instruction
                    }
                )

                answer = response.text

                if not answer:
                    answer = (
                        "Mi-a fugit inspirația. Și asta e rar. 😂 "
                        "Mai încearcă o dată."
                    )

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as error:
                st.error(
                    "Gusti a dat de belea: "
                    f"{error}"
                )

# CONVERSAȚIE NOUĂ
if st.button("🔄 Conversație nouă"):
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": random.choice(greetings)
        }
    ]
    st.rerun()
