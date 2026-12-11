# yt-dlp for AI agents

Use natural language to inspect media, save captions, select tracks, process playlists or diagnose yt-dlp commands. The [skill](skills/yt-dlp/SKILL.md) uses your installed CLI directly. Its [searchable reference](skills/yt-dlp/references/cli.md) covers the stable command groups, presets and compatibility notes. Site support depends on your installed version and the source.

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

## Checks

Reviewed 2026-12-11 with yt-dlp 2026.12.06. Scope limited to the packaged skill and local fixtures.

| Check | Result |
| --- | --- |
| Agent Skills metadata and standalone folder installation | ✅ Passed |
| Instructions, hidden controls and handling of untrusted metadata | ✅ Reviewed |
| Credential use, command arguments and output scope | ✅ Reviewed |
| Offline link discovery and local media processing | ✅ Passed |

See [workflow runs](https://github.com/jpigla/yt-dlp-skill/actions/workflows/checks.yml) and [maintenance instructions](MAINTAINING.md).

## Sources

GitHub fork of [lwmxiaobei/yt-dlp-skill](https://github.com/lwmxiaobei/yt-dlp-skill). The current implementation is independently written. The CLI reference is generated from the [yt-dlp manual](https://github.com/yt-dlp/yt-dlp) under the [Unlicense](https://github.com/yt-dlp/yt-dlp/blob/master/LICENSE). No yt-dlp executable is bundled.
