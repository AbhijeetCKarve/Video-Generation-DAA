#!/usr/bin/env python3
"""Narration for a lesson from the user's own ElevenLabs voice clone, one file per script line, with the phrase
timings the scheduler needs (NN.wav + NN.json, same layout as clone_voiceover.py writes).

The API key is never stored here or passed on the command line: the session's network proxy injects it into
requests to api.elevenlabs.io.

    python3 scripts/eleven_voiceover.py projects/daa-5.1/script-real.txt projects/daa-5.1/voice-real \\
        --voice-id <id> [--model eleven_v4] [--only 7 --only 12]
"""
import argparse
import base64
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

import soundfile as sf

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from ai_voiceover import POLISH, parse_script  # noqa: E402

SR = 48000
PAUSE = {"|": " "}


def tts(voice_id, text, model, stability):
    body = json.dumps({"text": text, "model_id": model,
                       "voice_settings": {"stability": stability, "similarity_boost": 0.8, "speed": 1.0}}).encode()
    req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps"
                                 "?output_format=mp3_44100_128", data=body,
                                 headers={"xi-api-key": "injected-by-proxy", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.load(r)
    return base64.b64decode(d["audio_base64"]), d["alignment"]


def phrase_times(phrases, alignment, total):
    """Character timings -> when each '|' phrase starts in the clip (the text sent is the phrases joined by a space)."""
    chars, starts = alignment["characters"], alignment["character_start_times_seconds"]
    pos, out = 0, []
    for ph in phrases:
        # first non-space character of this phrase
        while pos < len(chars) and chars[pos].isspace():
            pos += 1
        out.append(starts[pos] if pos < len(starts) else total)
        pos += len(ph)
    bounds = out + [total]
    return [{"text": ph, "start": round(bounds[i], 3), "end": round(bounds[i + 1], 3)} for i, ph in enumerate(phrases)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("outdir")
    ap.add_argument("--voice-id", required=True)
    ap.add_argument("--model", default="eleven_v4")
    ap.add_argument("--stability", type=float, default=0.55)
    ap.add_argument("--only", action="append", type=int)
    args = ap.parse_args()
    out = Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    for num, mood, phrases in parse_script(args.script):
        if args.only and int(num) not in args.only:
            continue
        text = " ".join(phrases)
        mp3, al = tts(args.voice_id, text, args.model, args.stability)
        raw = out / f"{num}.mp3"
        raw.write_bytes(mp3)
        # trim leading silence (keeps the timings honest), polish like every other line in the series
        lead = max(0.0, al["character_start_times_seconds"][0] - 0.06)
        wav = out / f"{num}.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{lead:.3f}", "-i", str(raw), "-ac", "1", "-ar", str(SR),
                        "-af", "areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,apad=pad_dur=0.15," + POLISH,
                        str(wav)], check=True)
        total = sf.info(wav).frames / SR
        al = {**al, "character_start_times_seconds": [max(0.0, t - lead) for t in al["character_start_times_seconds"]]}
        meta = {"mood": mood, "phrases": phrase_times(phrases, al, total), "model": args.model, "text": text}
        (out / f"{num}.json").write_text(json.dumps(meta, indent=1))
        raw.unlink()
        print(f"[{num}] {mood:8s} {total:5.1f}s  {text[:70]}", flush=True)
    print(f"Voice-over written to {out}")


if __name__ == "__main__":
    main()
