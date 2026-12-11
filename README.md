# Assistant IA local avec Docker Compose

Assistant de chat qui tourne entièrement en local, sans clé API : un conteneur **Ollama** sert le modèle `llama3.2:1b`, un conteneur **Streamlit** fournit l'interface web.

## Lancer le projet

```bash
docker compose up -d --build
docker compose exec ollama ollama pull llama3.2:1b   # une seule fois (~1,3 Go)
```

Puis ouvrir http://localhost:8501

## Améliorations

- Prompt système configurable (variable `SYSTEM_PROMPT`)
- Healthcheck sur Ollama : `web` attend que le serveur soit prêt
- Messages d'erreur clairs (serveur arrêté, modèle absent)
- Réponse affichée au fil de l'eau (streaming)

## Arrêter

```bash
docker compose down      # garde le modèle (volume ollama-data)
docker compose down -v   # supprime aussi le modèle
```
