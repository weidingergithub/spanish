"""Generate a slow Spanish MP3 and an MP4 with bilingual captions."""
import argparse
import csv
from pathlib import Path
import subprocess
import tempfile
import textwrap
import wave

ROOT = Path(__file__).resolve().parent
RATE = 24000
PAUSE = 0.9


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def stamp(seconds):
    centiseconds = round(seconds * 100)
    minutes, rest = divmod(centiseconds, 6000)
    whole, fraction = divmod(rest, 100)
    return f"{minutes // 60}:{minutes % 60:02}:{whole:02}.{fraction:02}"


def caption(text, width):
    safe = text.replace("{", "(").replace("}", ")").replace(chr(92), "/")
    return r"\N".join(textwrap.wrap(safe, width))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=["piper", "edge"])
    parser.add_argument("--model", type=Path, default=ROOT / "es_MX-claude-high.onnx")
    parser.add_argument("--script", type=Path, default=ROOT / "pilot.tsv")
    parser.add_argument("--output", type=Path, default=ROOT / "build")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    base = args.output.resolve() / args.engine
    with args.script.open(encoding="utf-8", newline="") as source:
        rows = list(csv.DictReader(source, delimiter="\t"))
    if not rows or any(not row["es"].strip() or not row["en"].strip() for row in rows):
        parser.error("Supply at least one complete Spanish and English pair.")

    events = []
    frame = 0
    with tempfile.TemporaryDirectory() as tmp:
        temp = Path(tmp)
        combined = temp / "narration.wav"
        with wave.open(str(combined), "wb") as track:
            track.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            for row in rows:
                raw = temp / ("sentence.wav" if args.engine == "piper" else "sentence.mp3")
                if args.engine == "piper":
                    run("piper", "-m", str(args.model), "-f", str(raw),
                        "--length-scale", "1.25", "--",
                        row["es"])
                else:
                    run("edge-tts", "--voice", "es-MX-DaliaNeural", "--rate=-20%",
                        "--text", row["es"], "--write-media", str(raw))
                normalized = temp / "normalized.wav"
                run("ffmpeg", "-v", "error", "-y", "-i", str(raw), "-ac", "1",
                    "-ar", str(RATE), "-c:a", "pcm_s16le", str(normalized))
                with wave.open(str(normalized), "rb") as segment:
                    count = segment.getnframes()
                    track.writeframes(segment.readframes(count))
                pause_frames = round(RATE * PAUSE)
                track.writeframes(bytes(2 * pause_frames))
                end = frame + count + pause_frames
                start_time, end_time = stamp(frame / RATE), stamp(end / RATE)
                for style, language, width in [("Spanish", "es", 42), ("English", "en", 53)]:
                    events.append(f"Dialogue: 0,{start_time},{end_time},{style},,0,0,0,,"
                                  + caption(row[language], width))
                frame = end

        subtitles = temp / "captions.ass"
        subtitles.write_text(HEADER + "\n".join(events) + "\n", encoding="utf-8")
        run("ffmpeg", "-v", "error", "-y", "-i", str(combined), "-c:a", "libmp3lame",
            "-b:a", "96k", str(base.with_suffix(".mp3")))
        run("ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
            "color=c=0x111827:s=1280x720:r=25", "-i", str(combined),
            "-vf", "ass=captions.ass", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", "-t", str(frame / RATE),
            str(base.with_suffix(".mp4")), cwd=temp)


HEADER = """[Script Info]
ScriptType: v4.00+
PlayResX: 1280
PlayResY: 720
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Spanish,DejaVu Sans,56,&H00F8FAFC,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,2,70,70,373,1
Style: English,DejaVu Sans,40,&H00CBD5E1,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,70,70,392,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""

if __name__ == "__main__":
    main()
