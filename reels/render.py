"""ffmpeg assembly: fast cuts with motion, real pictures, captions that pop, a series title card,
whooshes on scene changes, optional background music under the voice, and a progress bar."""
import random
import subprocess
from pathlib import Path

MOTIONS = ("zoom_in", "pan_right", "zoom_out", "pan_left", "pan_up")


def run(cmd: list[str], cwd: Path | None = None) -> None:
    # ffmpeg echoes the clip's own title/author tags, which aren't always UTF-8: never fail a reel over them
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {' '.join(cmd[:6])}...\n{p.stderr[-1500:]}")


def run_in(cwd: Path, cmd: list[str]) -> None:
    run(cmd, cwd)


def audio_length(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(path)], capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    return float(out.stdout.strip())


def scene_times(scenes: list[dict], words: list[dict], total: float) -> list[tuple[float, float]]:
    """Start/end of each scene, based on where its first word is spoken."""
    starts, idx = [], 0
    for sc in scenes:
        starts.append(words[min(idx, len(words) - 1)]["start"] if idx else 0.0)
        idx += len(sc["text"].split())
    ends = starts[1:] + [total]
    return list(zip(starts, ends))


def split_scene(start: float, end: float, cut_seconds: float) -> list[tuple[float, float]]:
    """Cut a scene into shots of about cut_seconds each (fast pacing)."""
    dur = max(end - start, 0.8)
    n = max(1, round(dur / cut_seconds))
    step = dur / n
    return [(start + i * step, start + (i + 1) * step) for i in range(n)]


def _motion(kind: str, W: int, H: int, dur: float, amount: float) -> str:
    """Filter that turns a W×H cover-cropped frame into a moving W×H frame."""
    big = f"trunc({W}*(1+{amount})/2)*2"
    if kind == "zoom_in":
        return (f"scale=w='trunc({W}*(1+{amount}*t/{dur:.3f})/2)*2':h=-2:eval=frame,crop={W}:{H}")
    if kind == "zoom_out":
        return (f"scale=w='trunc({W}*(1+{amount}*(1-t/{dur:.3f}))/2)*2':h=-2:eval=frame,crop={W}:{H}")
    if kind in ("pan_left", "pan_right"):
        x = f"(iw-ow)*t/{dur:.3f}" if kind == "pan_right" else f"(iw-ow)*(1-t/{dur:.3f})"
        return f"scale=w='{big}':h=-2,crop={W}:{H}:x='{x}':y='(ih-oh)/2'"
    return f"scale=w='{big}':h=-2,crop={W}:{H}:x='(iw-ow)/2':y='(ih-oh)*(1-t/{dur:.3f})'"


def make_shot(shot: dict, out: Path, i: int, cfg: dict) -> Path:
    """shot = {"path", "kind": "video"|"image", "dur", "offset"}."""
    r, e = cfg["reel"], cfg.get("editing", {})
    W, H, fps = r["width"], r["height"], r["fps"]
    dur = max(shot["dur"], 0.5)
    move = _motion(MOTIONS[i % len(MOTIONS)], W, H, dur, e.get("motion_amount", 0.10))
    cover = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
    enc = ["-t", f"{dur:.3f}", "-an", "-r", str(fps), "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "20", "-pix_fmt", "yuv420p", str(out)]
    if shot["kind"] == "image":
        # the real picture, whole and sharp, over a blurred copy of itself
        fg_w = int(W * 0.9)
        fc = (f"[0:v]{cover},boxblur=30:2,eq=brightness=-0.18[bg];"
              f"[0:v]scale={fg_w}:{int(H * 0.62)}:force_original_aspect_ratio=decrease,setsar=1[fg];"
              f"[bg][fg]overlay=(W-w)/2:(H-h)/2-{int(H * 0.09)},fps={fps},{move}[v]")
        run(["ffmpeg", "-y", "-loop", "1", "-framerate", str(fps), "-i", str(shot["path"]),
             "-filter_complex", fc, "-map", "[v]"] + enc)
    else:
        run(["ffmpeg", "-y", "-ss", f"{shot.get('offset', 0):.2f}", "-stream_loop", "-1", "-i", str(shot["path"]),
             "-vf", f"{cover},fps={fps},{move},eq=brightness=-0.06:saturation=1.12:contrast=1.05"] + enc)
    return out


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
Style: Cap,{c['font']},{c['font_size']},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,6,3,2,80,80,{int(r['height'] * 0.30)},1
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
        # one event per word so the word being spoken is highlighted; each new chunk pops in
        for j, w in enumerate(chunk):
            w_end = chunk[j + 1]["start"] if j + 1 < len(chunk) else chunk_end
            pop = "{\\fscx78\\fscy78\\t(0,90,\\fscx100\\fscy100)}" if j == 0 else ""
            text = " ".join(
                (f"{{\\c{c['highlight_color']}\\fscx112\\fscy112}}{x['word'].upper()}{{\\r}}" if k == j
                 else x["word"].upper())
                for k, x in enumerate(chunk))
            lines.append(f"Dialogue: 0,{_ts(w['start'])},{_ts(w_end)},Cap,,0,0,0,,{pop}{text}")
    path.write_text(header + "\n".join(lines) + "\n")


def make_whoosh(path: Path) -> Path:
    """A short soft whoosh made from filtered noise (no licence needed)."""
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anoisesrc=d=0.45:c=pink:a=0.6", "-af",
         "highpass=f=300,lowpass=f=5500,afade=t=in:d=0.18:curve=exp,afade=t=out:st=0.2:d=0.25,volume=0.55",
         "-ar", "44100", str(path)])
    return path


def pick_music(cfg: dict) -> Path | None:
    folder = Path(cfg.get("editing", {}).get("music_folder", "assets/music"))
    tracks = sorted(p for p in folder.glob("*") if p.suffix.lower() in (".mp3", ".m4a", ".wav", ".ogg"))
    return random.choice(tracks) if tracks else None


def build_reel(shots: list[dict], words, voice_mp3: Path, out: Path, cfg: dict, series: str = "",
               scene_starts: list[float] | None = None) -> Path:
    r, e = cfg["reel"], cfg.get("editing", {})
    W, H = r["width"], r["height"]
    work = out.parent
    total = audio_length(voice_mp3) + 0.5

    parts = [make_shot(s, work / f"part{i:02d}.mp4", i, cfg) for i, s in enumerate(shots)]
    concat = work / "concat.txt"
    concat.write_text("".join(f"file '{p.name}'\n" for p in parts))
    joined = work / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(joined)])

    subs = work / "captions.ass"
    write_ass(words, subs, cfg, series)

    inputs = ["-i", joined.name, "-i", str(voice_mp3.resolve()),
              "-f", "lavfi", "-i", f"color=0xFFE500:s={W}x{e.get('progress_bar_px', 12)}:d={total:.2f}"]
    bar_h = e.get("progress_bar_px", 12)
    fc = [f"[0:v]ass={subs.name}[cv]",
          f"[cv][2:v]overlay=x='-W+W*t/{total:.2f}':y=H-{bar_h}:shortest=1[v]"]
    music = pick_music(cfg)
    mix = ["[1:a]asplit=2[voice][key]" if music else "[1:a]anull[voice]"]
    labels = ["[voice]"]
    idx = 3

    cuts = [t for t in (scene_starts or [])[1:] if 0.5 < t < total - 0.5] if e.get("whooshes", True) else []
    if cuts:
        whoosh = make_whoosh(work / "whoosh.wav")
        inputs += ["-i", str(whoosh.resolve())]
        outs = "".join(f"[w{k}]" for k in range(len(cuts)))
        mix.append(f"[{idx}:a]asplit={len(cuts)}{outs}" if len(cuts) > 1 else f"[{idx}:a]anull[w0]")
        for k, t in enumerate(cuts):
            ms = int(max(t - 0.2, 0) * 1000)
            mix.append(f"[w{k}]adelay={ms}|{ms}[wd{k}]")
            labels.append(f"[wd{k}]")
        idx += 1

    if music:
        inputs += ["-stream_loop", "-1", "-i", str(music.resolve())]
        vol = e.get("music_volume", 0.18)
        mix.append(f"[{idx}:a]volume={vol},afade=t=out:st={max(total - 1.5, 0):.2f}:d=1.5[m0]")
        mix.append("[m0][key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[music]")
        labels.append("[music]")
        idx += 1

    if len(labels) > 1:
        mix.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=first,"
                   f"alimiter=limit=0.95[a]")
    else:
        mix.append("[voice]anull[a]")

    # bitrate capped so a 50s reel stays < 19 MB (Telegram bot download limit is 20 MB)
    run_in(work, ["ffmpeg", "-y"] + inputs + [
        "-filter_complex", ";".join(fc + mix), "-map", "[v]", "-map", "[a]",
        "-c:v", "libx264", "-preset", "veryfast", "-b:v", "2600k", "-maxrate", "2800k",
        "-bufsize", "5600k", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart", "-t", f"{total:.2f}", out.name])
    if out.stat().st_size > 19 * 1024 * 1024:
        raise RuntimeError("Reel is over 19 MB — lower reel.target_seconds in config.yaml")
    return out
