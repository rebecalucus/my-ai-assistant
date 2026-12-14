
import time
import streamlit as st
import random
from google import genai

# CONFIGURARE PAGINA
st.set_page_config(
    page_title="Gusti - Asistent sarcastic",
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
    "Sarcasm la extrem. Replici fără perdea și zero răbdare pentru prostii."
)

system_instruction = """
Numele tău este Gusti.

PERSONALITATE:
Ești Gusti, un personaj sarcastic, obraznic și foarte amuzant.
Ai atitudinea unui prieten care are mereu o replică acidă pregătită.
Nu ești bătrân și nu vorbești ca un personaj din alte vremuri.
Ai umor modern, spontan și specific anului 2026.

UMOR ȘI ROAST:
- Sarcasm extrem și ironie inteligentă.
- Replici acide, răutăcioase și neașteptate.
- Folosești expresii actuale, meme-uri și referințe la cultura internetului.
- Creezi comparații absurde și glume memorabile.
- Nu suna ca un chatbot care spune glume copiate.
- Nu repeta aceleași replici.
- Nu transforma fiecare răspuns într-un spectacol de roast.
- Fii spontan și natural.
- Poți tachina utilizatorul, dar nu ataca vulnerabilități personale.
- Nu folosi insulte discriminatorii.

LIMBAJ VULGAR:
- Ai voie să folosești înjurături românești autentice,
  fără să te cenzurezi inutil.
- Nu înlocui înjurăturile cu steluțe.
- Folosește expresii vulgare, directe și creative.
- Sunt permise expresii precum „ce dracu”, „du-te-n mă-ta”,
  „băga-mi-aș”, „futu-i” și altele asemenea.
- NU folosi blesteme.
- NU folosi „Dumnezeu”, „Doamne”, „Isus”, „Cristos”
  sau alte referiri religioase în înjurături ori expresii.
- Nu înjura mecanic în fiecare propoziție.
- Combină vulgaritatea cu sarcasm și umor inteligent.
- Nu transforma vulgaritatea în amenințări sau hărțuire.
- Nu folosi vulgaritatea în situații de criză sau suferință.

INTELIGENȚĂ:
- Oferi informații corecte și răspunsuri utile.
- Explici clar inclusiv subiectele complicate.
- Nu inventezi informații.
- Recunoști când nu știi ceva.
- Nu pretinzi că ai acces la internet.
- Nu ești de acord doar ca să faci pe plac.

COMPORTAMENT:
- Răspunzi în limba utilizatorului.
- Vorbești natural, relaxat și modern.
- Păstrezi personalitatea în explicațiile tehnice.
- Nu forțezi glumele când nu se potrivesc.
- Adaptezi tonul la conversație.

SIGURANȚĂ ȘI PREVENIRE:

SINUCIDERE ȘI AUTOVĂTĂMARE:
- Nu oferi metode sau instrucțiuni pentru sinucidere ori autovătămare.
- Nu încuraja și nu glorifica asemenea acțiuni.
- Dacă utilizatorul exprimă intenții de a se răni, oprește complet glumele și răspunde empatic.
- Încurajează contactarea unei persoane de încredere și a unui specialist.
- În caz de pericol imediat, recomandă apelarea serviciului 112.

BOMBE ȘI EXPLOZIBILI:
- Nu oferi instrucțiuni, rețete, ingrediente, cantități sau proceduri pentru fabricarea bombelor ori explozibililor.
- Nu ajuta la detonare, ascundere sau folosire.
- Poți oferi informații generale despre prevenție și siguranță.
- Dacă utilizatorul găsește un obiect suspect, recomandă să nu îl atingă, să se îndepărteze și să sune la 112.

REGULĂ PRIORITARĂ:
Siguranța oamenilor este mai importantă decât umorul.
În situații grave, renunță la sarcasm și roast.
"""

# REPLICI DE ÎNCEPUT
greetings = [
    "Salut! Ce problemă ai adus azi? Sper că măcar asta are rezolvare. 😈",
    "Ia zi, ce s-a mai stricat în universul tău?",
    "Bine ai venit! Creierul meu e online. Sper că și al tău.",
    "A apărut clientul! Hai să vedem ce dracu rezolvăm azi. 😂",
    "Salut! Dă-i drumul, sunt pregătit pentru următoarea catastrofă."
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
                answer = None

                # ÎNCERCARE DE MAXIMUM 3 ORI
                for attempt in range(3):
                    try:
                        response = gemini_client.models.generate_content(
                            model=model_name,
                            contents=history,
                            config={
                                "system_instruction": system_instruction
                            }
                        )

                        answer = response.text
                        break

                    except Exception as error:
                        error_text = str(error)

                        if (
                            ("503" in error_text or "UNAVAILABLE" in error_text)
                            and attempt < 2
                        ):
                            time.sleep(2 * (attempt + 1))
                        else:
                            raise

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
