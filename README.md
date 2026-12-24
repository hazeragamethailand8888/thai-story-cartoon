# บ้านนี้มีเรื่อง — Thai comedy story cartoons (daily, automated)

Every day GitHub Actions writes a new ~4-8 minute Thai comedy story script (Gemini), voices it with
two Thai voices (edge-tts), renders a 1080x1920 cartoon (Pillow + ffmpeg) and publishes it on
GitHub Pages (`docs/`). Open the Pages site on a phone, save the newest clip, upload it to TikTok
with the caption shown on the page.

- `story/story_gemini.py` — story outline + beats (Thai, JSON schema)
- `story/story_art.py` — cast (Mom, Lulu, Ben) + sets (room, kitchen, market, street) + props
- `story/story_engine.py` — scene renderer + burned-in Thai subtitles + video build
- `story/story_pipeline.py` — end-to-end: story -> TTS -> timing -> audio mix -> mp4
- `story/make_index.py` — builds `docs/index.html` + keeps the newest 7 clips
- `.github/workflows/story.yml` — daily at 20:00 UTC (03:00 Thailand) + manual run
