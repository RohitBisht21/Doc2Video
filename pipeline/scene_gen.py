"""Turn parsed document JSON into a scene script.

Uses Gemini (free tier) when GEMINI_API_KEY is set; otherwise falls back to a
deterministic rule-based generator so the pipeline always works.
"""
import json
import os
import re
import sys

GEMINI_MODEL = "gemini-2.0-flash"
GEMINI_URL = ("https://generativelanguage.googleapis.com/v1beta/models/"
              f"{GEMINI_MODEL}:generateContent")

PROMPT = """You are a video script writer for motion-graphic product walkthroughs.
Given this parsed product document, produce a JSON scene script. Rules:
- 1 intro scene, 1 feature scene per major feature (max 6), 1 outro scene.
- Keep feature scenes in the same order as the document sections.
- narration: conversational, energetic, 25-45 words per scene.
- bullets: 2-4 short punchy phrases (max 6 words each) per feature scene.
- brand.primary/accent: pick hex colors matching the product's vibe.
- Respond with ONLY valid JSON, schema:
{"brand":{"name":str,"primary":"#hex","accent":"#hex"},
 "scenes":[
  {"type":"intro","title":str,"subtitle":str,"narration":str},
  {"type":"feature","title":str,"bullets":[str],"narration":str},
  {"type":"outro","title":str,"tagline":str,"narration":str}]}

DOCUMENT:
"""

STOP_TAIL = {"using", "your", "from", "the", "a", "an", "of", "to", "in",
             "on", "for", "with", "and", "or", "that", "by", "as", "are",
             "is", "can", "will", "make", "makes", "land"}


def first_sentences(text, max_words=40):
    sents = re.split(r"(?<=[.!?])\s+", text.strip())
    out, n = [], 0
    for s in sents:
        w = len(s.split())
        if n and n + w > max_words:
            break
        out.append(s)
        n += w
    return " ".join(out)


def key_phrases(text, max_items=3):
    sents = re.split(r"(?<=[.!?])\s+", text.strip())
    bullets = []
    for s in sents[:max_items]:
        clause = re.split(r",| so | and | with ", s)[0].strip().rstrip(".")
        words = clause.split()
        if len(words) > 6:
            words = words[:6]
        while words and words[-1].lower() in STOP_TAIL:
            words.pop()
        clause = " ".join(words)
        if len(clause.split()) >= 2:
            bullets.append(clause)
    return bullets


def fallback_scenes(parsed):
    name = parsed["title"].split("-")[0].split(":")[0].strip()
    sub = (parsed["title"].split("-", 1)[1].strip()
           if "-" in parsed["title"] else "Product Walkthrough")
    scenes = [{
        "type": "intro",
        "title": name,
        "subtitle": sub,
        "narration": f"Meet {name}. " + first_sentences(parsed["intro"], 35),
    }]
    for sec in parsed["sections"][:6]:
        scenes.append({
            "type": "feature",
            "title": sec["heading"],
            "bullets": key_phrases(sec["text"]),
            "narration": first_sentences(sec["text"], 40),
        })
    scenes.append({
        "type": "outro",
        "title": name,
        "tagline": "Work smarter. Start today.",
        "narration": (f"That's {name} in a nutshell. Less busywork, happier "
                      "customers, one simple workspace. Try it today."),
    })
    return {"brand": {"name": name, "primary": "#4F46E5", "accent": "#22D3EE"},
            "scenes": scenes}


def gemini_scenes(parsed, api_key):
    import urllib.request
    doc = {k: v for k, v in parsed.items() if k != "images"}
    body = json.dumps({
        "contents": [{"parts": [{"text": PROMPT + json.dumps(doc)}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }).encode()
    req = urllib.request.Request(
        f"{GEMINI_URL}?key={api_key}", data=body,
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(text)


def generate(parsed):
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        try:
            return gemini_scenes(parsed, key)
        except Exception as e:
            print(f"Gemini failed ({e}); using fallback generator")
    return fallback_scenes(parsed)


if __name__ == "__main__":
    src = sys.argv[1] if len(sys.argv) > 1 else "work/parsed.json"
    out = sys.argv[2] if len(sys.argv) > 2 else "work/scenes.json"
    with open(src) as f:
        parsed = json.load(f)
    scenes = generate(parsed)
    with open(out, "w") as f:
        json.dump(scenes, f, indent=2)
    print(f"Scene script -> {out} ({len(scenes['scenes'])} scenes)")
