# doc2video - Document to Motion-Graphic Walkthrough Video

Turns a Word/PDF product feature document into a motion-graphic walkthrough
video with AI voiceover, synced captions, background music and your doc's
screenshots. 100% free tools.

## How it works

```
.docx/.pdf -> parse (text+images) -> scene script (Gemini free tier)
           -> voiceover (edge-tts) -> captions (word timestamps)
           -> Remotion render -> walkthrough.mp4
```

| Step | Tool | Cost |
|------|------|------|
| Parse doc + extract images | python-docx / pdfplumber | free |
| Scene script | Gemini API free tier (rule-based fallback) | free |
| Voiceover | edge-tts (Microsoft neural voices) | free |
| Captions | word timestamps from edge-tts | free |
| Music | generated pad loop (pipeline/make_music.py) | free |
| Render | Remotion + headless Chrome | free (individuals) |
| Hosting | GitHub Actions | free |

## Quick start (local)

Requirements: Python 3.10+, Node 18+, ffmpeg.

```bash
pip install -r pipeline/requirements.txt
cd video && npm install && cd ..

export GEMINI_API_KEY=your_key   # optional but recommended
python3 pipeline/run.py samples/FlowDesk.docx --tts edge

cd video
npx remotion render src/index.ts Walkthrough out/walkthrough.mp4 --props=../work/props.json
```

Live-preview/edit templates: `cd video && npx remotion studio`

## Run on GitHub Actions

See SETUP.md - push this folder to a repo, add 4 secrets, run the
"Render walkthrough video" workflow. Salesforce can trigger it with one
HTTP callout and gets the MP4 back in Files automatically.

## Project layout

```
pipeline/    parse_doc.py, scene_gen.py, tts.py, run.py, sf_io.py
video/       Remotion project (src/scenes = animated templates)
.github/     render.yml workflow (repository_dispatch + manual)
samples/     sample input document with embedded screenshots
assets/      music.mp3 (regenerate: python3 pipeline/make_music.py)
work/        intermediate artifacts (gitignored)
```

## Features

- Doc images automatically appear in matching feature scenes (tilted
  screenshot panels, alternating left/right layouts)
- Word-synced captions + progress bar + scene transitions
- Brand colors picked by Gemini (or set in scenes.json)
- TTS backends: `edge` (production), `piper`/`pico` (offline fallbacks)
- Change voice: EDGE_VOICE in pipeline/tts.py (`edge-tts --list-voices`)

## Roadmap (Phase 4)

Salesforce app: LWC upload + status page, Apex callout to GitHub
(`repository_dispatch`), video lands back in Files via sf_io.py upload.
