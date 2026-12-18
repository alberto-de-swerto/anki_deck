# Contributing to AnkiGen

Use the [development setup](README.md#development) to start the Vue frontend and FastAPI service. Frontend changes live in `frontend/src/`. The reviewed card fields and server-side Anki model live in `api/cards.py`.

Run the [verification commands](README.md#verification) before opening a change. For export changes, exercise a word with a multiline context, edit its translation, download the file and reimport it into the same named deck.

The static exporter reads its note type from `docs/preview/at-first-light.apkg`. If the model or templates change, download the sample again from the local studio and check that both builds import into Anki. To build the browser-only version, run `VITE_STATIC_DEMO=true npm run build` inside `frontend/`.

Pull requests should describe the user-visible change and how it was verified. Include a screenshot when the interaction or layout changes.
