# Spanish story audio proof of concept

**Scope.** Test slow, full-sentence Mexican Spanish narration on the opening of [La bolsa equivocada](https://chatgpt.com/library?file_id=libfile_390a4a62ffe48191a639e999560a25dc&account_id=personal), a beginner story with 50 target words. The pilot uses seven cues and 48 running words from the opening. The [complete bilingual transcript](transcript.md) covers all three scenes, and [story.tsv](story.tsv) is the matching input for rendering.

## Results · November 29, 2026

| Voice | Tested setting | MP4 duration | MP3 | Captioned MP4 |
| --- | --- | ---: | --- | --- |
| Piper Claude, `es_MX-claude-high` | Length scale 1.25, offline synthesis after the model download | 27.57 s | [MP3](https://chatgpt.com/library?file_id=libfile_33d0bfd3be30819190e21c00a63489de&account_id=personal) | [MP4](https://chatgpt.com/library?file_id=libfile_526bffd1d0948191ae8cfe0ce186d67c&account_id=personal) |
| Edge TTS Dalia, `es-MX-DaliaNeural` | Rate −20%, online synthesis | 34.88 s | [MP3](https://chatgpt.com/library?file_id=libfile_03c8f4d7f6208191b8fb92bb69b5898f&account_id=personal) | [MP4](https://chatgpt.com/library?file_id=libfile_eceeff042320819190bcd9cbba635cba&account_id=personal) |

The four pilot files are also checked in under [media/](media/).

Both engines read the same Spanish cues and use the same 0.9-second added pause. The pace settings are engine-specific. At these settings Dalia takes about seven seconds longer across the excerpt. Both MP3s and both 720p H.264/AAC videos decoded successfully. Spot checks of rendered frames confirmed legible Spanish on top and the English translation below. Captions use the duration of each rendered audio segment plus its pause. The voices are labeled Mexican Spanish. Monterrey-specific pronunciation, perceived naturalness, and ease of comprehension need a listening check. The output levels differ, so match volume before comparing voices.

**First audition.** Start with Dalia if extra listening time between words is helpful. Replay the same excerpt with Claude and compare how well you can follow the time phrase, question intonation, and sentence boundaries without looking at the English. Piper is the practical default if offline production and reproducibility matter most. Edge TTS sends the Spanish lines to Microsoft's online service. This run initially encountered a certificate verification error with Edge TTS's bundled CA store. Using the execution environment's trusted system CA bundle resolved it while keeping certificate verification enabled.

## Reproduce the pilot

Use Python 3.12, FFmpeg with libass, libx264 and libmp3lame, and the DejaVu Sans font. Run these commands from this folder.

```sh
python -m venv .venv
# Linux or macOS. On Windows, activate with .venv\Scripts\Activate.ps1 in PowerShell.
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m piper.download_voices es_MX-claude-high
python render.py piper
python render.py edge
```

The renderer uses [pilot.tsv](pilot.tsv) by default and produces an MP3 and MP4 per engine in `build/`. Each TSV row has a Spanish narration cue and its English translation. Only Spanish is narrated. The video shows both lines through the pause after the cue.

## Scale to the full story

A full-story smoke test with Piper generated a 3-minute-35-second MP4 from all 65 cues. FFmpeg decoded the video through to the end without errors.

1. Audition the two samples at comparable volume. Choose the voice and pace that make short phrases easiest to recognize by ear.
2. Run `python render.py piper --script story.tsv --output full` for Claude or change `piper` to `edge` for Dalia. The 65 cues cover the full narrative. For chapter-length clips, split the TSV at the three headings in the transcript and keep the header in each input.
3. Review questions, names, dialogue transitions and the longest caption pairs. Keep the captions on one combined video layer so both languages remain visible together. In practice, listen to the MP3 first, then replay with the video or transcript if a phrase gets lost.
4. Reuse the cue format for the next batch of 50 words. Check listening recognition with a familiar sentence first, then a sentence that changes just one detail.

References: [Piper](https://github.com/OHF-Voice/piper1-gpl), [Claude model card](https://huggingface.co/rhasspy/piper-voices/blob/main/es/es_MX/claude/high/MODEL_CARD), [Edge TTS](https://github.com/rany2/edge-tts), [FFmpeg subtitle filters](https://ffmpeg.org/ffmpeg-filters.html#subtitles).
