# Phase 1 — Persona AI

A Streamlit conversational AI prototype with LangChain-managed short-term memory, multiple isolated sessions, and a persona stored per session.

## Run

From the `Week12` directory, activate the requested environment and start the app:

```bash
conda activate crewenv
pip install -r phase1/requirements.txt
streamlit run phase1/app.py
```

The app loads `OPENAI_API_KEY` from `phase1/.env` or the parent `Week12/.env`. See `.env.example` for the expected format.

## Design

- Each chat has its own in-memory `ChatMessageHistory` and persona.
- Switching sessions preserves each session's messages for the current browser session.
- **Clear current session** removes only the selected chat's messages.
- Persona instructions are maintained in `prompts.md` and validated when loaded.
- `ChatRequest`, `ChatResponse`, and `SessionInfo` provide Pydantic input/output contracts.
- Memory is intentionally session-scoped and is not persisted to disk or a database.

