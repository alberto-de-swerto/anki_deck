# AnkiGen · Vocabulary studio

Turn an English passage into an English–Russian Anki deck. Pick a word, keep the sentence where you found it, edit its translation and take the finished cards into Anki.

**[Open the live studio](https://alberto-de-swerto.github.io/anki_deck/)** · **[Download the eight-card sample](docs/preview/at-first-light.apkg?raw=true)** · [Run locally](#run-locally)

[![AnkiGen studio showing the illustrated practice passage and the custom-text and dictionary entry points](docs/preview/studio.png)](https://alberto-de-swerto.github.io/anki_deck/)

### Try it in a minute

1. Open **Разобрать пример** to load *At first light*, a short woodland passage. Select *warbler* to see it in the sentence where it first appears.
2. Change the translation or uncheck words you already know. Click the flashcard to reveal its reverse. The tab remembers your edits across reloads.
3. Choose **Скачать .apkg** and open the file in Anki. The CSV option exports the same selection, including your edits.

Bring your own passage with **Из своего текста**, or browse **287 distinct entries** from the original bilingual starter dictionary. The local lookup matches English word forms, keeps the first occurrence and skips common function words. For words outside the dictionary, the editor asks for a translation before export.

<details>
<summary>See the card editor</summary>

![Vocabulary selection, an editable flashcard and both export formats](docs/preview/editor.png)

</details>

## How it works

| Component | Responsibility |
| --- | --- |
| Vue 3 studio | Extracts vocabulary, keeps source sentences, previews both sides of a card and stores the draft in the current browser tab. |
| GitHub Pages demo | Runs the editor and both exports in the browser. SQLite WebAssembly loads on the first Anki export. The sample package supplies the note type and schema. |
| FastAPI service | Serves the built app and validates the reviewed deck. Each export builds its own SQLite collection in memory using genanki. |
| Optional AI workflow | Uses OpenAI for examples, spaCy to check target lemmas and Genius for song lookup. Includes the original in-text, list and swipe selectors. |

The browser and API exporters use the same deck name and word to derive stable note identities. Reimporting an edited translation into the same named deck lets Anki match the existing note. CSV uses UTF-8, semicolons and quoted fields for multiline examples.

## Run locally

With Docker Compose installed, run the following from the repository root.

```sh
docker compose up --build
```

Open [the studio](http://127.0.0.1:8000) or [the API explorer](http://127.0.0.1:8000/docs). The default build needs no tokens.

### Development

Use Python 3.11 and Node.js 22. Start the API in one terminal.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r api/requirements-test.txt
python -m uvicorn api.main:app --reload
```

Start Vite in another terminal. It proxies API calls to port 8000.

```sh
cd frontend
npm ci
npm run dev
```

### Optional AI examples and lyrics

Set `INSTALL_AI=1` and `OPENAI_API_KEY` in a local `.env` file, then run `docker compose up --build`. Add `GENIUS_ACCESS_TOKEN` to enable song lookup. Open **Расширенный режим с AI** in the local studio. Selected vocabulary and source sentences go to OpenAI. Artist and title queries go to Genius.

For a native Python installation, install `api/requirements-ai.txt` and export the keys in the API process environment. The GitHub Pages demo runs independently of these integrations.

## Verification

```sh
.venv/bin/python -m pytest -q tests
npm --prefix frontend ci
npm --prefix frontend test
npm --prefix frontend run build
```

The Python suite opens the exported collection and checks note identity, concurrent requests, field escaping and input validation. The frontend suite covers extraction and CSV round trips. Playwright exercises the built app through review, reload and file download, including the mobile layout.

With the production build served on port 8000, run the browser checks from `frontend/`.

```sh
npx playwright install chromium
npm run test:e2e
```

## Project history

AnkiGen began as a six-person language-learning project. Viktor K., Ivan K., Anastasia P., Ilya S., Albert M. and Vadim G. built the original generator, selection modes, bilingual vocabulary and AI workflow. This personal fork adds the browser-only studio, a stateless export service, reproducible builds and end-to-end checks. The original reports and architecture diagrams describe the team prototype. [Original repository](https://github.com/AnkiGen/anki_deck) · [Team reports](docs/reports) · [MIT license](LICENSE)

The woodland illustration was created for this edition with ImageGen. [Artwork and prompt](docs/preview/artwork.md)
