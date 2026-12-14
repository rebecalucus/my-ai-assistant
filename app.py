import streamlit as st

# Compatibilitate cu biblioteca de cookie-uri
st.cache = st.cache_data

import random
from google import genai
from supabase import create_client
from streamlit_cookies_manager import EncryptedCookieManager

# --------------------------------------------------
# 1. CONFIGURAREA PAGINII
# --------------------------------------------------

st.set_page_config(
    page_title="Gusti - Filosof de cârciumă",
    page_icon="😈"
)

# --------------------------------------------------
# 2. IDENTITATEA ANONIMĂ A VIZITATORULUI
# --------------------------------------------------

cookies = EncryptedCookieManager(
    prefix="gusti/",
    password=st.secrets["COOKIE_PASSWORD"]
)

if not cookies.ready():
    st.stop()

# --------------------------------------------------
# 3. CONECTAREA LA GEMINI ȘI SUPABASE
# --------------------------------------------------

gemini_client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

model_name = "gemini-3.5-flash-lite"

supabase = create_client(
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_KEY"]
)

# --------------------------------------------------
# 4. AUTENTIFICAREA ANONIMĂ
# --------------------------------------------------

def get_user_session():

    access_token = cookies.get("gusti_access")
    refresh_token = cookies.get("gusti_refresh")

    if access_token and refresh_token:
        try:
            response = supabase.auth.set_session(
                access_token,
                refresh_token
            )

            session = response.session

            if session:
                cookies["gusti_access"] = session.access_token
                cookies["gusti_refresh"] = session.refresh_token
                cookies.save()

                return session

        except Exception:
            pass

    response = supabase.auth.sign_in_anonymously()

    session = response.session

    if not session:
        raise Exception("Nu am putut crea identitatea anonimă.")

    cookies["gusti_access"] = session.access_token
    cookies["gusti_refresh"] = session.refresh_token
    cookies.save()

    return session


try:
    user_session = get_user_session()
    user_id = user_session.user.id

except Exception as error:
    st.error(f"Nu am putut conecta memoria lui Gusti: {error}")
    st.stop()

# --------------------------------------------------
# 5. IDENTITATEA ȘI PERSONALITATEA LUI GUSTI
# --------------------------------------------------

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
dar vorbește ca un prieten cu gura mare.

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
- Nu ești de acord cu utilizatorul doar ca să-i faci pe plac.
- Păstrezi personalitatea chiar și în explicațiile tehnice.
- Adaptezi umorul la situație.

MEMORIE:
Mai jos sunt amintirile pe care utilizatorul a ales
explicit să le salveze.
Folosește-le numai când sunt relevante.
Nu inventa amintiri și nu pretinde că știi lucruri
care nu apar în această listă.

AMINTIRI:
{memories}
"""

greetings = [
    "Salut! Gusti la datorie. Hai să vedem ce belea filosofică ai azi. 😈",
    "Ia loc, comandă o cafea imaginară și spune ce te doare. Gusti ascultă!",
    "Bine ai venit! Am procesor, păreri și zero diplomă în tăcere.",
    "A apărut clientul! Să înceapă dezbaterea dintre inteligență și prostie. 😂",
    "Salutare! Viața e scurtă, întrebările sunt multe și eu am replicile pregătite."
]

# --------------------------------------------------
# 6. MEMORIA PERSONALĂ
# --------------------------------------------------

st.subheader("🧠 Memoria lui Gusti")

consent = st.checkbox(
    "Sunt de acord ca Gusti să salveze în memoria mea "
    "informațiile pe care îi cer explicit să le țină minte."
)

st.caption(
    "Nu salvăm automat conversațiile. "
    "Memoria este separată pentru fiecare vizitator."
)

memories = []

if consent:
    try:
        result = (
            supabase.table("gusti_memory")
            .select("id, memory")
            .eq("user_id", str(user_id))
            .execute()
        )

        memories = result.data or []

        st.caption(
            f"Amintiri salvate: {len(memories)}"
        )

    except Exception as error:
        st.error(f"Nu pot accesa memoria: {error}")

if st.button("🗑️ Șterge toate amintirile mele"):
    if not consent:
        st.warning("Activează mai întâi acordul pentru memorie.")
    else:
        try:
            (
                supabase.table("gusti_memory")
                .delete()
                .eq("user_id", str(user_id))
                .execute()
            )

            st.success("Memoria ta a fost ștearsă.")
            st.rerun()

        except Exception as error:
            st.error(f"Nu am putut șterge memoria: {error}")

# --------------------------------------------------
# 7. INIȚIALIZAREA CONVERSAȚIEI
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": random.choice(greetings)
        }
    ]

# --------------------------------------------------
# 8. AFIȘAREA CONVERSAȚIEI
# --------------------------------------------------

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# --------------------------------------------------
# 9. PRIMIREA MESAJULUI
# --------------------------------------------------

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

    message_lower = user_message.lower().strip()

    # --------------------------------------------------
    # 10. SALVAREA EXPLICITĂ A UNEI AMINTIRI
    # --------------------------------------------------

    memory_triggers = [
        "gusti, ține minte că",
        "gusti tine minte ca",
        "ține minte că",
        "tine minte ca",
        "gusti, memorează",
        "gusti, memoreaza"
    ]

    matched_trigger = next(
        (
            trigger for trigger in memory_triggers
            if message_lower.startswith(trigger)
        ),
        None
    )

    if matched_trigger:

        memory_text = user_message[len(matched_trigger):].strip()

        if not consent:
            answer = (
                "Aș ține minte, dar nu mi-ai dat acordul "
                "pentru memorie. Bifează căsuța de mai sus "
                "și încearcă din nou. 😈"
            )

        elif not memory_text:
            answer = "Ce anume să țin minte? Nu sunt ghicitor la bâlci."

        else:
            try:
                supabase.table("gusti_memory").insert({
                    "user_id": str(user_id),
                    "memory": memory_text
                }).execute()

                answer = (
                    "Am pus la păstrare în memoria ta: "
                    f"**{memory_text}** 😈"
                )

            except Exception as error:
                answer = f"Am încercat să țin minte, dar am dat de belea: {error}"

        with st.chat_message("assistant"):
            st.markdown(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    # --------------------------------------------------
    # 11. ȘTERGEREA MEMORIEI PRIN MESAJ
    # --------------------------------------------------

    elif (
        "gusti, șterge memoria" in message_lower
        or "gusti, sterge memoria" in message_lower
    ):

        if not consent:
            answer = "Activează acordul pentru memorie ca să pot șterge amintirile."

        else:
            try:
                (
                    supabase.table("gusti_memory")
                    .delete()
                    .eq("user_id", str(user_id))
                    .execute()
                )

                answer = "Gata, memoria ta este curată. Ca un pahar spălat după o seară lungă. 😂"

            except Exception as error:
                answer = f"Nu am putut șterge memoria: {error}"

        with st.chat_message("assistant"):
            st.markdown(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer
        })

    # --------------------------------------------------
    # 12. RĂSPUNSUL NORMAL AL LUI GUSTI
    # --------------------------------------------------

    else:

        memory_text = "\n".join(
            f"- {item['memory']}"
            for item in memories
        )

        if not consent:
            memory_text = "Nu există amintiri disponibile."

        history = []

        for message in st.session_state.messages:
            history.append(
                f"{message['role']}: {message['content']}"
            )

        with st.chat_message("assistant"):
            with st.spinner("Gusti își pregătește replica... 😈"):

                try:
                    response = gemini_client.models.generate_content(
                        model=model_name,
                        contents="\n".join(history),
                        config={
                            "system_instruction": system_instruction.format(
                                memories=memory_text
                            )
                        }
                    )

                    answer = response.text

                    if not answer:
                        answer = "Mi-a fugit inspirația. Și asta e rar. 😂"

                    st.markdown(answer)

                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as error:
                    st.error(f"Gusti a dat de belea: {error}")
                    st.session_state.messages.pop()

# --------------------------------------------------
# 13. CONVERSAȚIE NOUĂ
# --------------------------------------------------

if st.button("🔄 Conversație nouă"):

    st.session_state.messages = [
        {
            "role": "assistant",
            "content": random.choice(greetings)
        }
    ]

    st.rerun()
