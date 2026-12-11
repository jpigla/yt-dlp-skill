# Media recipes

Each row gives arguments to insert before the URL separator in the base command. Quotes group one argument in a POSIX shell. Omit the quote characters in an argument array. Replace OUT with a dedicated directory.

| Goal | Arguments |
| --- | --- |
| Inspect tracks without saving | `--simulate -F` |
| Inspect languages and caption types | `--simulate --list-subs` |
| Save media with a short, stable name | `-P OUT -o "%(extractor_key)s-%(id)s.%(ext)s"` |
| Cap video at 720p, including fallback | `-f "bv[height<=720]+ba/b[height<=720]"` |
| Select specific tracks from the listing | `-f "VIDEO_ID+AUDIO_ID"` |
| Prefer H.264 and AAC | `-S "vcodec:h264,acodec:aac"` |
| Preserve the best available audio stream | `-f ba` |
| Convert speech to MP3 | `-x --audio-format mp3 --audio-quality 192K` |
| Save manual English captions only | `--skip-download --write-subs --sub-langs en --convert-subs srt -P OUT` |
| Use machine captions only | `--skip-download --write-auto-subs --sub-langs "en.*" -P OUT` |
| Attach subtitles and chapters to video | `--write-subs --sub-langs en --embed-subs --embed-chapters --merge-output-format mkv` |
| Extract a time range | `--download-sections "*00:01:00-00:01:30"` |
| Save a thumbnail only | `--skip-download --write-thumbnail -P OUT` |

For sidecar-only tasks leave out the media-write flags. Check for actual files even after a zero exit status. Missing captions can produce a warning. Label machine captions accurately. Live chat can appear among subtitles, so select languages explicitly.

## Choosing formats

A slash selects the next available alternative, a plus merges tracks and a comma requests separate outputs. A sort preference can exceed a limit. Use a filter for a hard limit. Avoid hard-coded site IDs across videos. If no qualifying format exists, report it before relaxing constraints.

Merging, audio conversion and clipping generally require FFmpeg. Use `--remux-video mp4` for compatible streams and `--recode-video mp4` only when conversion is requested and needed. A container alone says little about codecs. Remuxing can fail for incompatible streams. Re-encoding can lose quality. Cuts can start near a keyframe. For tighter cuts discuss the cost of `--force-keyframes-at-cuts`.

## Extra processing

Inspect chapters before using `--split-chapters` or `--remove-chapters`. Preserve the source when edits matter. Distinguish `--embed-metadata` from writing a separate JSON file. SponsorBlock options contact an additional service and removal changes content. Use them only when requested. Look up preset expansions before combining them with manual options.
