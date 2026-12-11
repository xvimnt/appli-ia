import json
import os
import requests
import streamlit as st

OLLAMA = os.getenv("OLLAMA_URL", "http://ollama:11434")
MODEL = os.getenv("MODEL", "llama3.2:1b")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "Tu es un assistant de révision pour étudiants. Réponds toujours en français, de façon concise.",
)


def error_message(exc):
    """Traduit une exception en message clair avec l'action à mener."""
    if isinstance(exc, requests.ConnectionError):
        return (
            f"Impossible de joindre Ollama à l'adresse {OLLAMA}. "
            "Vérifiez que le service tourne : `docker compose ps`, "
            "puis `docker compose start ollama`."
        )
    if isinstance(exc, requests.Timeout):
        return "Ollama n'a pas répondu à temps. Réessayez, ou utilisez un modèle plus léger."
    if "not found" in str(exc):
        return (
            f"Le modèle `{MODEL}` n'est pas téléchargé. "
            f"Lancez : `docker compose exec ollama ollama pull {MODEL}`"
        )
    return f"Erreur inattendue : {exc}"


def stream_ollama(messages):
    """Envoie la conversation à Ollama et renvoie la réponse morceau par morceau."""
    with requests.post(
        f"{OLLAMA}/api/chat",
        json={"model": MODEL, "messages": messages, "stream": True},
        stream=True,
        timeout=300,
    ) as r:
        # Chaque ligne est un objet JSON contenant un morceau de texte.
        for line in r.iter_lines():
            if not line:
                continue
            chunk = json.loads(line)
            if "error" in chunk:
                raise RuntimeError(chunk["error"])
            yield chunk.get("message", {}).get("content", "")


st.title("Mon assistant IA")

if "msgs" not in st.session_state:
    st.session_state.msgs = []

for m in st.session_state.msgs:
    st.chat_message(m["role"]).write(m["content"])

if prompt := st.chat_input("Posez votre question"):
    st.session_state.msgs.append({"role": "user", "content": prompt})
    st.chat_message("user").write(prompt)

    # Le prompt système est ajouté au moment de l'appel, pas stocké dans l'historique.
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + st.session_state.msgs

    with st.chat_message("assistant"):
        try:
            # write_stream affiche le texte au fil de l'eau et renvoie la réponse complète.
            answer = st.write_stream(stream_ollama(messages))
        except Exception as exc:
            # On retire la question restée sans réponse pour garder un historique cohérent.
            st.session_state.msgs.pop()
            st.error(error_message(exc))
        else:
            st.session_state.msgs.append({"role": "assistant", "content": answer})
