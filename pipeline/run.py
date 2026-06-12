"""End-to-end pipeline: document -> parse -> scenes -> TTS -> Remotion props.

Usage:
  python3 pipeline/run.py samples/FlowDesk.docx [--tts edge|piper|pico]
"""
import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
import parse_doc
import scene_gen
import tts

FPS = 30
TAIL_PAD_MS = 700
TRANSITION_FRAMES = 15


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("document")
    ap.add_argument("--tts", default="edge", choices=["edge", "piper", "pico"])
    ap.add_argument("--work", default="work")
    ap.add_argument("--video-dir", default="video")
    args = ap.parse_args()
    os.makedirs(args.work, exist_ok=True)

    print("[1/4] Parsing document...")
    parsed = parse_doc.parse(args.document, os.path.join(args.work, "images"))
    with open(os.path.join(args.work, "parsed.json"), "w") as f:
        json.dump(parsed, f, indent=2)
    print(f"      title: {parsed['title']} | {len(parsed['sections'])} sections")

    print("[2/4] Generating scene script...")
    script = scene_gen.generate(parsed)
    scenes_file = os.path.join(args.work, "scenes.json")
    with open(scenes_file, "w") as f:
        json.dump(script, f, indent=2)
    print(f"      {len(script['scenes'])} scenes")

    print(f"[3/4] Voiceover + captions ({args.tts})...")
    piper_model = os.environ.get(
        "PIPER_MODEL", os.path.join(args.work, "voice/en_US-lessac-medium.onnx"))
    tts_file = tts.run(scenes_file, os.path.join(args.work, "audio"),
                       args.tts, piper_model)
    with open(tts_file) as f:
        tts_results = json.load(f)

    print("[4/4] Building Remotion props...")
    public = os.path.join(args.video_dir, "public")
    public_audio = os.path.join(public, "audio")
    os.makedirs(public_audio, exist_ok=True)
    for i, r in enumerate(tts_results):
        shutil.copy(r["audio"], os.path.join(public_audio, f"scene_{i}.mp3"))

    # attach each section's image to its feature scene (order-aligned)
    section_images = [s.get("image") for s in parsed["sections"]]
    feature_scenes = [s for s in script["scenes"] if s["type"] == "feature"]
    public_img = os.path.join(public, "images")
    for scene, img in zip(feature_scenes, section_images):
        if not img:
            continue
        os.makedirs(public_img, exist_ok=True)
        name = os.path.basename(img)
        shutil.copy(img, os.path.join(public_img, name))
        scene["image"] = f"images/{name}"

    # optional background music
    music_src = None
    if os.path.exists("assets/music.mp3"):
        shutil.copy("assets/music.mp3", os.path.join(public, "music.mp3"))
        music_src = "music.mp3"

    props_scenes = []
    for i, (scene, r) in enumerate(zip(script["scenes"], tts_results)):
        dur_ms = r["durationMs"] + TAIL_PAD_MS
        props_scenes.append({
            **scene,
            "audioSrc": f"audio/scene_{i}.mp3",
            "durationInFrames": round(dur_ms * FPS / 1000),
            "captions": r["captions"],
        })
    props = {"brand": script["brand"], "fps": FPS, "musicSrc": music_src,
             "transitionFrames": TRANSITION_FRAMES, "scenes": props_scenes}
    props_file = os.path.join(args.work, "props.json")
    with open(props_file, "w") as f:
        json.dump(props, f, indent=2)
    total = sum(s["durationInFrames"] for s in props_scenes)
    print(f"Done. props -> {props_file} | total ~{total / FPS:.1f}s")


if __name__ == "__main__":
    main()
