#!/usr/bin/env python3
"""
Reusable Chinese documentary voiceover + procedural ambient score builder.
Reads a declarative JSON spec of acts and generates:
  - <out-dir>/master_audio.wav (48kHz stereo 16-bit PCM with sidechain ducking)
  - <out-dir>/timeline.json    (exact act & subtitle timestamps for video rendering)

Example spec JSON:
{
  "title": "教育消亡与突触同步：十年寒窗坍缩为一秒",
  "voice": "zh-CN-YunjianNeural",
  "rate": "+6%",
  "roots": [65.41, 73.42, 82.41, 65.41, 73.42, 87.31, 73.42, 65.41, 58.27, 65.41],
  "pulse_period": 0.5,
  "pulse_freq": 1046.5,
  "chime_dark": 587.33,
  "chime_light": 783.99,
  "acts": [
    {
      "code": "01", "sig": "10 YR -> 1 SEC", "title": "...", "en": "...", "theme": "dark",
      "lines": ["第一句旁白。", "第二句旁白。"]
    }
  ]
}
"""
import argparse
import asyncio
import json
import os
import subprocess
import wave
import numpy as np

SR = 48000


async def synth_line(text: str, out_mp3: str, voice: str, rate: str):
    import edge_tts
    comm = edge_tts.Communicate(text, voice, rate=rate)
    await comm.save(out_mp3)


def mp3_to_pcm(mp3_path: str) -> np.ndarray:
    wav_path = mp3_path.replace(".mp3", ".wav")
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", mp3_path,
            "-af",
            "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-42dB,"
            "areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-42dB,areverse",
            "-ar", str(SR), "-ac", "1", "-f", "wav", wav_path,
        ],
        check=True,
    )
    with wave.open(wav_path, "rb") as w:
        raw = w.readframes(w.getnframes())
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0


async def build_audio(spec_path: str, out_dir: str):
    os.makedirs(out_dir, exist_ok=True)
    spec = json.load(open(spec_path, encoding="utf-8"))
    acts = spec["acts"]
    voice = spec.get("voice", "zh-CN-YunjianNeural")
    rate = spec.get("rate", "+6%")
    roots = spec.get("roots", [65.41, 73.42, 82.41, 65.41, 73.42, 87.31, 73.42, 65.41, 58.27, 65.41])
    pulse_period = float(spec.get("pulse_period", 0.5))
    pulse_freq = float(spec.get("pulse_freq", 1046.5))
    chime_dark = float(spec.get("chime_dark", 587.33))
    chime_light = float(spec.get("chime_light", 783.99))

    total_lines = sum(len(a["lines"]) for a in acts)
    print(f"Synthesizing {total_lines} voiceover lines ({voice}, rate={rate})...")
    tasks = []
    for ai, act in enumerate(acts):
        for li, text in enumerate(act["lines"]):
            tasks.append(synth_line(text, os.path.join(out_dir, f"vo_{ai:02d}_{li}.mp3"), voice, rate))
    await asyncio.gather(*tasks)

    lead_in = 0.65
    inter_line = 0.14
    inter_act = 0.56
    tail_pad = 2.30

    t_cursor = 0.0
    acts_meta = []
    subs_meta = []
    segments = []

    for ai, act in enumerate(acts):
        act_start = t_cursor
        t_cursor += lead_in if ai == 0 else inter_act * 0.5

        for li, text in enumerate(act["lines"]):
            pcm = mp3_to_pcm(os.path.join(out_dir, f"vo_{ai:02d}_{li}.mp3"))
            dur = len(pcm) / SR
            s_start = t_cursor
            s_end = s_start + dur
            segments.append((s_start, pcm))
            subs_meta.append({
                "act": ai,
                "start": round(s_start, 3),
                "end": round(s_end, 3),
                "text": text,
            })
            t_cursor = s_end + (inter_line if li < len(act["lines"]) - 1 else inter_act * 0.5)

        if ai == len(acts) - 1:
            t_cursor += tail_pad

        acts_meta.append({
            "act": ai,
            "code": act["code"],
            "sig": act.get("sig", ""),
            "title": act["title"],
            "en": act.get("en", ""),
            "theme": act.get("theme", "dark"),
            "start": round(act_start, 3),
            "end": round(t_cursor, 3),
        })

    total_dur = round(t_cursor, 3)
    n_samples = int(np.ceil(total_dur * SR))

    vo = np.zeros(n_samples, dtype=np.float32)
    for s_start, pcm in segments:
        idx = int(round(s_start * SR))
        end = min(n_samples, idx + len(pcm))
        vo[idx:end] += pcm[:end - idx]
    vo = vo * (0.86 / (np.max(np.abs(vo)) + 1e-6))

    t = np.arange(n_samples, dtype=np.float32) / SR
    root_curve = np.zeros(n_samples, dtype=np.float32)
    for ai, am in enumerate(acts_meta):
        i0 = int(am["start"] * SR)
        i1 = min(n_samples, int(am["end"] * SR))
        root_curve[i0:i1] = roots[ai % len(roots)]

    win = int(SR * 0.5)
    root_smooth = np.convolve(root_curve, np.ones(win, dtype=np.float32) / win, mode="same")
    root_smooth[:win] = roots[0]
    root_smooth[-win:] = roots[(len(acts_meta) - 1) % len(roots)]

    p1 = 2 * np.pi * np.cumsum(root_smooth) / SR
    p2 = 2 * np.pi * np.cumsum(root_smooth * 1.498) / SR
    p3 = 2 * np.pi * np.cumsum(root_smooth * 2.003) / SR
    p4 = 2 * np.pi * np.cumsum(root_smooth * 1.997) / SR
    p5 = 2 * np.pi * np.cumsum(root_smooth * 2.996) / SR

    swell = 0.66 + 0.34 * np.sin(2 * np.pi * 0.085 * t)
    pad_l = (0.34 * np.sin(p1) + 0.19 * np.sin(p2) + 0.13 * np.sin(p3) + 0.05 * np.sin(p5)) * swell
    pad_r = (0.34 * np.sin(p1) + 0.19 * np.sin(p2 + 0.45) + 0.13 * np.sin(p4) + 0.05 * np.sin(p5 + 0.55)) * swell

    spk = (t / pulse_period) % 1.0
    spk_env = np.exp(-spk * 48.0) * (1.0 - np.exp(-spk * 520.0))
    spk_sig = spk_env * np.sin(2 * np.pi * pulse_freq * t) * 0.022
    pad_l += spk_sig * 0.92
    pad_r += spk_sig * 1.08

    chime_l = np.zeros(n_samples, dtype=np.float32)
    chime_r = np.zeros(n_samples, dtype=np.float32)
    for ai, am in enumerate(acts_meta):
        i0 = int(am["start"] * SR)
        dur_c = int(1.8 * SR)
        i1 = min(n_samples, i0 + dur_c)
        tc = np.arange(i1 - i0, dtype=np.float32) / SR
        freq = chime_dark if am["theme"] == "dark" else chime_light
        env = np.exp(-tc * 2.8) * (1.0 - np.exp(-tc * 115.0))
        sig = (0.6 * np.sin(2 * np.pi * freq * tc) + 0.28 * np.sin(2 * np.pi * freq * 1.5 * tc)) * env * 0.10
        chime_l[i0:i1] += sig * (0.85 if ai % 2 == 0 else 1.15)
        chime_r[i0:i1] += sig * (1.15 if ai % 2 == 0 else 0.85)

    vo_abs = np.abs(vo)
    duck_win = int(SR * 0.18)
    duck_env = np.convolve(vo_abs, np.ones(duck_win, dtype=np.float32) / duck_win, mode="same")
    duck_gain = np.clip(1.0 - duck_env * 3.4, 0.34, 1.0)

    fade_in = np.minimum(1.0, t / 1.2)
    fade_out = np.minimum(1.0, np.maximum(0.0, (total_dur - t) / 2.2))
    env_master = fade_in * fade_out

    bgm_l = (pad_l * 0.30 * duck_gain + chime_l) * env_master
    bgm_r = (pad_r * 0.30 * duck_gain + chime_r) * env_master

    mix_l = np.tanh((vo * 0.92 + bgm_l) * 1.05) * 0.95
    mix_r = np.tanh((vo * 0.92 + bgm_r) * 1.05) * 0.95

    stereo = np.stack([mix_l, mix_r], axis=1)
    pcm16 = np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16)

    wav_out = os.path.join(out_dir, "master_audio.wav")
    with wave.open(wav_out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm16.tobytes())

    tl_out = os.path.join(out_dir, "timeline.json")
    with open(tl_out, "w", encoding="utf-8") as f:
        json.dump(
            {
                "title": spec.get("title", ""),
                "duration": total_dur,
                "acts": acts_meta,
                "subtitles": subs_meta,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )

    print(f"AUDIO_READY duration={total_dur:.2f}s wav={wav_out} timeline={tl_out}")


def main():
    ap = argparse.ArgumentParser(description="Build Chinese voiceover + ambient score + timeline.json")
    ap.add_argument("--spec", required=True, help="Path to audio_spec.json")
    ap.add_argument("--out-dir", required=True, help="Output directory")
    args = ap.parse_args()
    asyncio.run(build_audio(args.spec, args.out_dir))


if __name__ == "__main__":
    main()
