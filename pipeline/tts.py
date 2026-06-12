"""Generate per-scene voiceover + word-timed captions.

Backends:
  edge  - edge-tts (Microsoft neural voices, free, exact word timestamps).
          Use in production (GitHub Actions / local machine).
  piper - Piper TTS, fully offline neural voice. Word timings estimated.
Caption chunks are grouped from word timings (~max 38 chars per chunk).
"""
import asyncio
import json
import os
import re
import subprocess
import sys

EDGE_VOICE = "en-US-AndrewNeural"


def audio_duration_ms(path: str) -> int:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path], capture_output=True, text=True)
    return int(float(out.stdout.strip()) * 1000)


def estimate_words(text: str, total_ms: int):
    """Distribute duration across words proportional to length (for piper)."""
    words = text.split()
    weights = [len(w) + 2.5 for w in words]  # +2.5 ~ pause/space cost
    total_w = sum(weights)
    t, out = 0.0, []
    for w, wt in zip(words, weights):
        dur = total_ms * wt / total_w
        out.append({"text": w, "startMs": int(t), "endMs": int(t + dur)})
        t += dur
    return out


async def edge_synth(text: str, path: str):
    import edge_tts
    com = edge_tts.Communicate(text, EDGE_VOICE, rate="+4%")
    words = []
    with open(path, "wb") as f:
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                words.append({
                    "text": chunk["text"],
                    "startMs": chunk["offset"] // 10000,
                    "endMs": (chunk["offset"] + chunk["duration"]) // 10000,
                })
    return words


def pico_synth(text: str, path: str):
    """SVOX Pico offline voice (sandbox demo fallback). Set PICO2WAVE_CMD to
    override the pico2wave invocation (e.g. with LD_PRELOAD shims)."""
    wav = path.rsplit(".", 1)[0] + ".wav"
    cmd = os.environ.get("PICO2WAVE_CMD", "pico2wave")
    subprocess.run(cmd.split() + ["-l", "en-US", "-w", wav, text], check=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav,
                    "-af", "loudnorm,atempo=1.06", "-b:a", "128k", path],
                   check=True)
    os.remove(wav)
    return estimate_words(text, audio_duration_ms(path))


def piper_synth(text: str, path: str, model: str):
    wav = path.rsplit(".", 1)[0] + ".wav"
    subprocess.run(
        [sys.executable, "-m", "piper", "--model", model,
         "--output_file", wav],
        input=text, text=True, check=True, capture_output=True)
    # normalize loudness + convert to mp3 (smaller, remotion-friendly)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav,
                    "-af", "loudnorm", "-b:a", "128k", path], check=True)
    os.remove(wav)
    return estimate_words(text, audio_duration_ms(path))


def chunk_captions(words, max_chars: int = 38):
    chunks, cur, cur_len = [], [], 0
    for w in words:
        wl = len(w["text"]) + 1
        if cur and cur_len + wl > max_chars:
            chunks.append(cur)
            cur, cur_len = [], 0
        cur.append(w)
        cur_len += wl
    if cur:
        chunks.append(cur)
    return [{"text": " ".join(w["text"] for w in c),
             "startMs": c[0]["startMs"], "endMs": c[-1]["endMs"]}
            for c in chunks]


def synth_scene(narration: str, path: str, backend: str, piper_model: str):
    narration = re.sub(r"\s+", " ", narration).strip()
    if backend == "edge":
        words = asyncio.run(edge_synth(narration, path))
    elif backend == "piper":
        words = piper_synth(narration, path, piper_model)
    elif backend == "pico":
        words = pico_synth(narration, path)
    else:
        raise ValueError(f"unknown tts backend {backend}")
    return {"audio": path, "durationMs": audio_duration_ms(path),
            "captions": chunk_captions(words)}


def run(scenes_file: str, out_dir: str, backend: str, piper_model: str):
    with open(scenes_file) as f:
        script = json.load(f)
    os.makedirs(out_dir, exist_ok=True)
    results = []
    for i, scene in enumerate(script["scenes"]):
        path = os.path.join(out_dir, f"scene_{i}.mp3")
        r = synth_scene(scene["narration"], path, backend, piper_model)
        results.append(r)
        print(f"  scene {i} ({scene['type']}): {r['durationMs']}ms, "
              f"{len(r['captions'])} caption chunks")
    out = os.path.join(out_dir, "tts.json")
    with open(out, "w") as f:
        json.dump(results, f, indent=2)
    return out


if __name__ == "__main__":
    backend = sys.argv[1] if len(sys.argv) > 1 else "edge"
    model = os.environ.get("PIPER_MODEL", "work/voice/en_US-lessac-medium.onnx")
    run("work/scenes.json", "work/audio", backend, model)
