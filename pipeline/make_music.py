"""Generate a soft ambient music loop (royalty-free, made from scratch).

Creates assets/music.mp3 — a 16s pad loop (Am - F - C - G) that Remotion
loops under the voiceover at low volume.
"""
import math
import os
import struct
import subprocess
import wave

SR = 44100
BAR = 4.0  # seconds per chord
CHORDS = [
    [220.00, 261.63, 329.63],  # A minor
    [174.61, 220.00, 261.63],  # F major
    [130.81 * 2, 164.81 * 2, 196.00 * 2],  # C major (up an octave)
    [196.00, 246.94, 293.66],  # G major
]


def render():
    total = int(SR * BAR * len(CHORDS))
    samples = [0.0] * total
    for ci, chord in enumerate(CHORDS):
        start = int(ci * BAR * SR)
        n = int(BAR * SR)
        for i in range(n):
            t = i / SR
            # fade in/out per bar for smooth chord changes
            env = min(1.0, t / 0.8, (BAR - t) / 0.8)
            v = 0.0
            for f in chord:
                # detuned pair of sines = soft pad
                v += math.sin(2 * math.pi * f * t)
                v += math.sin(2 * math.pi * (f * 1.003) * t) * 0.6
                v += math.sin(2 * math.pi * (f / 2) * t) * 0.5  # sub octave
            samples[start + i] += v * env * 0.05
    os.makedirs("assets", exist_ok=True)
    with wave.open("assets/music.wav", "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        frames = b"".join(
            struct.pack("<h", max(-32767, min(32767, int(s * 32767))))
            for s in samples
        )
        w.writeframes(frames)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", "assets/music.wav",
         "-af", "lowpass=f=1800,areverse,afade=d=0.02,areverse,afade=d=0.02",
         "-b:a", "128k", "assets/music.mp3"], check=True)
    os.remove("assets/music.wav")
    print("assets/music.mp3 created")


if __name__ == "__main__":
    render()
