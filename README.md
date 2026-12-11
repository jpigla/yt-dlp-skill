# yt-dlp Agent Skill for Codex and Claude Code

[![Skill checks](https://github.com/jpigla/yt-dlp-skill/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/jpigla/yt-dlp-skill/actions/workflows/checks.yml)
[![skills.sh](https://skills.sh/b/jpigla/yt-dlp-skill)](https://skills.sh/jpigla/yt-dlp-skill/yt-dlp)

Inspect video formats, download authorized media, extract audio, save subtitles and process playlists with [yt-dlp](https://github.com/yt-dlp/yt-dlp). This [Agent Skill](skills/yt-dlp/SKILL.md) works with Codex, Claude Code and other [Agent Skills](https://agentskills.io/specification) clients that can run local commands.

Ask for a specific result, such as "Save only the manual English captions for this talk as SRT." The skill guides your agent through track selection, file handling and verification. Its [CLI reference](skills/yt-dlp/references/cli.md) covers stable options, presets and compatibility notes. Site support depends on your installed version and the source.

## Install

Install [yt-dlp and optional dependencies](skills/yt-dlp/references/setup.md) first. Use an agent with permission to run local commands. With the [Skills CLI](https://github.com/vercel-labs/skills), run:

```sh
npx skills add jpigla/yt-dlp-skill --skill yt-dlp
```

Or clone this repository and copy **only** the [yt-dlp folder](skills/yt-dlp) into the skill directory your client reads. Keep SKILL.md, references and scripts together. Example project locations:

| Client | Destination |
| --- | --- |
| Codex | `.agents/skills/yt-dlp/` |
| Claude Code | `.claude/skills/yt-dlp/` |

Reload the client and ask it to use the yt-dlp skill to explain a format selector without fetching anything. To remove the manual installation, remove the copied directory. Updating the skill and updating yt-dlp are independent.

## Try it

- "List the manual and automatic caption languages for this talk. Save nothing."
- "Download my video at up to 720p. If no format fits, tell me."
- "Save just the English subtitles for items 2 through 5 of my playlist as SRT."
- "Find links in this text file without visiting them."

Use sources you have permission to access and process. The optional Python helper reads selected text locally. Media operations contact the selected service and may follow redirects. Review unfamiliar destinations and keep private links out of shared logs.

## Private link handling

Version 1.0.1 changes offline link discovery to return origin previews. To keep full links, use the explicit export mode in a private directory. The destination must be new. For example, from the installed skill directory:

```sh
python3 -I scripts/links.py --file selected.txt
python3 -I scripts/links.py --file selected.txt --export private/links.txt
python3 -I scripts/links.py --file selected.txt --inspect 1
```

Only the last command contacts a media source. Inspection accepts a fixed set of options and returns numeric facts and a live flag when available. Run it only for a trusted, authorized destination. The helper does not isolate network access. The [full CLI](skills/yt-dlp/references/cli.md) remains available separately. Its raw output and any exported file can contain secrets.

## Checks

Reviewed 2026-12-11 with yt-dlp 2026.12.06. Scope limited to the packaged skill and local fixtures.

| Check | Result |
| --- | --- |
| Agent Skills metadata and standalone folder installation | ✅ Passed |
| Instructions, hidden controls and handling of untrusted metadata | ✅ Reviewed |
| Hidden URL components and exclusive private export | ✅ Passed |
| Typed metadata filtering and rejection of extra inspection flags | ✅ Passed |
| Offline link discovery and local media processing | ✅ Passed |

External scanners assess different risks. See the [Snyk report](https://skills.sh/jpigla/yt-dlp-skill/yt-dlp/security/snyk) for findings about signed URLs, untrusted metadata and commands that change local state.

See [workflow runs](https://github.com/jpigla/yt-dlp-skill/actions/workflows/checks.yml) and [maintenance instructions](MAINTAINING.md).

## License and credits

The original work by jpigla is available under the [MIT License](LICENSE). The generated CLI reference uses the [yt-dlp manual](https://github.com/yt-dlp/yt-dlp) under the [Unlicense](https://github.com/yt-dlp/yt-dlp/blob/master/LICENSE). No yt-dlp executable is bundled.

This project started as a fork of [lwmxiaobei/yt-dlp-skill](https://github.com/lwmxiaobei/yt-dlp-skill). The current implementation was written independently. The MIT license does not apply to the historical upstream files.
