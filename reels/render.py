"""ffmpeg assembly: vertical B-roll cut to the narration + bold animated captions."""
import subprocess
from pathlib import Path


def run(cmd: list[str]) -> None:
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {' '.join(cmd[:6])}...\n{p.stderr[-1500:]}")


def audio_length(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True)
    return float(out.stdout.strip())


def scene_times(scenes: list[dict], words: list[dict], total: float) -> list[tuple[float, float]]:
    """Start/end of each scene, based on where its first word is spoken."""
    starts, idx = [], 0
    for sc in scenes:
        starts.append(words[min(idx, len(words) - 1)]["start"] if idx else 0.0)
        idx += len(sc["text"].split())
    ends = starts[1:] + [total]
    return list(zip(starts, ends))


def _ts(t: float) -> str:
    h, rem = divmod(max(t, 0), 3600)
    m, s = divmod(rem, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_ass(words: list[dict], path: Path, cfg: dict, series: str = "") -> None:
    c, r = cfg["captions"], cfg["reel"]
    n = c["words_per_chunk"]
    header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {r['width']}
PlayResY: {r['height']}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{c['font']},{c['font_size']},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,3,5,80,80,0,1
Style: Series,{c['font']},{int(c['font_size'] * 0.62)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,2,0,3,18,0,8,80,80,{int(r['height'] * 0.12)},1
Style: Brand,{c['font']},{int(c['font_size'] * 0.38)},{c['highlight_color']},&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,4,0,1,3,0,8,80,80,{int(r['height'] * 0.12) - int(c['font_size'] * 0.5)},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    if series:  # series title card for the first ~2 seconds (boxed, top of frame)
        secs = cfg.get("series_card_seconds", 2.2)
        lines.append(f"Dialogue: 1,{_ts(0)},{_ts(secs)},Brand,,0,0,0,,{{\\fad(150,250)}}THE ATTENTION INDEX")
        lines.append(f"Dialogue: 1,{_ts(0)},{_ts(secs)},Series,,0,0,0,,{{\\fad(150,250)}}{series.upper()}")
    for i in range(0, len(words), n):
        chunk = words[i:i + n]
        chunk_end = words[i + n]["start"] if i + n < len(words) else chunk[-1]["end"] + 0.3
        # one event per word so the word being spoken is highlighted
        for j, w in enumerate(chunk):
            w_end = chunk[j + 1]["start"] if j + 1 < len(chunk) else chunk_end
            text = " ".join(
                (f"{{\\c{c['highlight_color']}\\fscx110\\fscy110}}{x['word'].upper()}{{\\r}}" if k == j
                 else x["word"].upper())
                for k, x in enumerate(chunk))
            lines.append(f"Dialogue: 0,{_ts(w['start'])},{_ts(w_end)},Cap,,0,0,0,,{text}")
    path.write_text(header + "\n".join(lines) + "\n")


def build_reel(scenes, words, voice_mp3: Path, clips: list[Path], out: Path, cfg: dict,
               series: str = "") -> Path:
    r = cfg["reel"]
    W, H, fps = r["width"], r["height"], r["fps"]
    work = out.parent
    total = audio_length(voice_mp3) + 0.5
    times = scene_times(scenes, words, total)

    parts = []
    for i, ((start, end), clip) in enumerate(zip(times, clips)):
        dur = max(end - start, 0.8)
        part = work / f"part{i:02d}.mp4"
        run(["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(clip), "-t", f"{dur:.3f}",
             "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={fps},"
                    f"eq=brightness=-0.06",  # slight darken so captions pop
             "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(part)])
        parts.append(part)

    concat = work / "concat.txt"
    concat.write_text("".join(f"file '{p.name}'\n" for p in parts))
    joined = work / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(joined)])

    subs = work / "captions.ass"
    write_ass(words, subs, cfg, series)

    # bitrate capped so a 45s reel stays < 19 MB (Telegram bot download limit is 20 MB)
    run_in(work, ["ffmpeg", "-y", "-i", joined.name, "-i", str(voice_mp3.resolve()),
         "-vf", f"ass={subs.name}", "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "veryfast", "-b:v", "2600k", "-maxrate", "2800k",
         "-bufsize", "5600k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
         "-movflags", "+faststart", "-t", f"{total:.2f}", out.name])
    if out.stat().st_size > 19 * 1024 * 1024:
        raise RuntimeError("Reel is over 19 MB — lower reel.target_seconds in config.yaml")
    return out


def run_in(cwd: Path, cmd: list[str]) -> None:
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg failed:\n{p.stderr[-1500:]}")
