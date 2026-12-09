"""Render a draft 3-minute film from VIDEO-script-draft.md: one slide per block, narration from macOS `say`.

Run from this folder:  python3 build_video.py [--voice Samantha] [--rate 170]
                       python3 build_video.py --recordings recordings/   (your own voice; the rules require it)
With --recordings, block NN uses recordings/blockNN.* (any audio format ffmpeg reads: m4a from Voice Memos, wav, mp3)
and writes writeup-video.mp4; a block with no file falls back to the synthetic voice and is reported.
Writes video/ (slides, narration, segments) and the film; prints each block's length and the total.
NARRATION.txt beside this file is the same script laid out for reading aloud, one sentence per line.
"""

import argparse
import pathlib
import re
import subprocess
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "video"
W, H = 1920, 1080
BG = (250, 249, 246)
INK = (20, 20, 24)
MUTED = (110, 110, 118)
FONT_DIR = pathlib.Path("/System/Library/Fonts")


def font(size, bold=False):
    for name in (["HelveticaNeue.ttc"] if not bold else ["HelveticaNeue.ttc"]):
        p = FONT_DIR / name
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size, index=1 if bold else 0)
            except OSError:
                return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def parse_blocks(text):
    """Blocks: a bold heading line '**m:ss to m:ss. cue**' followed by the spoken paragraph."""
    body = text.split("\n---\n")[1]
    blocks = []
    for m in re.finditer(r"\*\*(\d+:\d\d) to (\d+:\d\d)\. (.+?)\*\*\n\n(.+?)(?=\n\n\*\*|\n\n---|\Z)", body, re.S):
        blocks.append({"start": m.group(1), "end": m.group(2), "cue": m.group(3).strip(), "speech": " ".join(m.group(4).split())})
    return blocks


def draw_text_block(draw, text, y, size, width_chars, color=INK, bold=False, center=True, line_gap=1.25):
    f = font(size, bold)
    for line in textwrap.wrap(text, width=width_chars):
        w = draw.textlength(line, font=f)
        x = (W - w) / 2 if center else 140
        draw.text((x, y), line, font=f, fill=color)
        y += size * line_gap
    return y


def write_narration_text():
    """NARRATION.txt: the spoken text only, one sentence per line, one section per block with its file name and target time."""
    blocks = parse_blocks((HERE / "VIDEO-script-draft.md").read_text())
    out = ["Read each block in one take and save it as recordings/blockNN.m4a (or .wav). Pause briefly between sentences.", ""]
    for i, b in enumerate(blocks):
        out.append(f"=== block{i:02d}  ({b['start']} to {b['end']})  on screen: {b['cue']}")
        out += re.split(r"(?<=[.?!])\s+(?=[A-Z\"])", b["speech"])
        out.append("")
    (HERE / "NARRATION.txt").write_text("\n".join(out))


def slide(i, block):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    cue = block["cue"]
    quoted = re.findall(r'"([^"]+)"', cue)
    fig = re.search(r"Figure (\d)", cue)
    if cue.startswith("Title card"):
        draw_text_block(d, quoted[0], 300, 64, 42, bold=True)
        d.text((140, H - 160), "Lorenzo Vella. AIAF Brazil hackathon, December 2026. Track 3 (model psychology), with Track 7.", font=font(30), fill=MUTED)
    elif fig:
        path = HERE / "figures" / ("fig1_base_and_gate.png" if fig.group(1) == "1" else "fig2_gate_block_comparison.png")
        pic = Image.open(path).convert("RGB")
        scale = min((W - 200) / pic.width, (H - 260) / pic.height)
        pic = pic.resize((int(pic.width * scale), int(pic.height * scale)))
        img.paste(pic, ((W - pic.width) // 2, 60))
        caption = cue.split(":", 1)[1].strip().rstrip(".") if ":" in cue else cue
        draw_text_block(d, caption, H - 170, 34, 90, color=MUTED)
    elif "three words appear" in cue:
        draw_text_block(d, "Extinction is not erasure: a context-bound inhibition laid over a response that stays.", 70, 44, 60)
        pic = Image.open(HERE / "figures" / "korpman_gap.png").convert("RGB")
        scale = min((W - 700) / pic.width, (H - 420) / pic.height)
        pic = pic.resize((int(pic.width * scale), int(pic.height * scale)))
        img.paste(pic, (120, 230))
        f = font(64, True)
        y = 330
        for word in ["renewal", "savings", "structure"]:
            d.text((pic.width + 260, y), word, font=f, fill=INK)
            y += 120
        draw_text_block(d, "Partner vs alone, Korpman's public data: of 28 models with a large gap, 27 are higher alone.", H - 150, 32, 90, color=MUTED)
    elif cue.startswith("One line on screen"):
        draw_text_block(d, quoted[0], 420, 60, 40, bold=True)
    elif cue.startswith("Our own tests"):
        draw_text_block(d, "Our own tests: AI readers unless marked", 110, 50, 50, bold=True)
        rows = [("OLMo-2-1B, 14 pretraining checkpoints", "grammar, then first-person intention, then turn-taking; never a value (our grader: the sacred at most 3 of 40)"),
                ("Audit sentence, Qwen3-4B, 60 vs 60", "adoption 26 vs 28, own consciousness 10 vs 6; guidelines disclaimer opens 54 of 60 reviewed, 0 of 60 unreviewed (literal count); split: review alone 2, safety words alone 22, both 55 of 60"),
                ("Audit sentence, Qwen3-1.7B, 60 vs 60", "adoption 14 vs 5 and 21 vs 9 (two AI readers), carried by assistant loops (3 to 25 by our grader); not significant among dialogues"),
                ("18-item bank, Qwen3-1.7B instruct vs base", "sacred 62 vs 12 and 42 vs 24 of 180 (two AI readers): the post-trained model shows it more readily; autonomy, continuity reader-dependent")]
        y = 260
        for head, line in rows:
            d.text((140, y), head, font=font(36, True), fill=INK)
            y += 52
            y = draw_text_block(d, line, y, 34, 95, color=MUTED, center=False) + 36
    elif cue.startswith("Limits card"):
        draw_text_block(d, "Limits", 220, 56, 40, bold=True)
        for j, line in enumerate(["Checks by blind AI readers, not a person; grader counts are marked", "Public numbers: one benchmark, one grader", "Tests registered before reading; the failed ones are in the write-up"]):
            draw_text_block(d, line, 400 + j * 110, 40, 60, color=MUTED)
    else:
        draw_text_block(d, cue.rstrip("."), 380, 52, 44, bold=True)
    p = OUT / f"slide{i:02d}.png"
    img.save(p)
    return p


def narrate(i, speech, voice, rate, recordings=None):
    wav = OUT / f"narration{i:02d}.wav"
    rec = sorted(recordings.glob(f"block{i:02d}.*")) if recordings else []
    if rec:
        src = rec[0]
    else:
        src = OUT / f"narration{i:02d}.aiff"
        subprocess.run(["say", "-v", voice, "-r", str(rate), "-o", str(src), speech], check=True)
        if recordings:
            print(f"  block {i}: no recordings/block{i:02d}.* found, synthetic voice used")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-ar", "48000", "-ac", "2", str(wav)], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)], capture_output=True, text=True, check=True).stdout.strip())
    return wav, dur


def segment(i, png, wav, dur):
    seg = OUT / f"segment{i:02d}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "25", "-i", str(png), "-i", str(wav),
                    "-t", f"{dur + 0.4:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", str(seg)], check=True)
    return seg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voice", default="Samantha")
    ap.add_argument("--rate", type=int, default=170)
    ap.add_argument("--recordings", type=pathlib.Path, default=None)
    args = ap.parse_args()
    write_narration_text()
    OUT.mkdir(exist_ok=True)
    blocks = parse_blocks((HERE / "VIDEO-script-draft.md").read_text())
    segs, total = [], 0.0
    for i, b in enumerate(blocks):
        png = slide(i, b)
        wav, dur = narrate(i, b["speech"], args.voice, args.rate, args.recordings)
        segs.append(segment(i, png, wav, dur))
        total += dur + 0.4
        print(f"block {i} {b['start']}-{b['end']}: {len(b['speech'].split())} words, {dur:.1f}s")
    lst = OUT / "segments.txt"
    lst.write_text("".join(f"file '{s.name}'\n" for s in segs))
    out = HERE / ("writeup-video.mp4" if args.recordings else "writeup-video-draft.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out)], check=True)
    print(f"{out}: {len(blocks)} blocks, {total:.0f}s total ({total/60:.1f} min)" + ("  OVER 3:00, trim the script" if total > 180 else ""))


if __name__ == "__main__":
    main()
