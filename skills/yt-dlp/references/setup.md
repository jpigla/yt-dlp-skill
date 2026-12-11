# Setup and recovery

Use a trusted installation from the [upstream installation guide](https://github.com/yt-dlp/yt-dlp/wiki/Installation). Check the existing package manager before changing anything. For an isolated Python installation with Python 3.11 or newer:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -U "yt-dlp[default]"
.venv/bin/yt-dlp --ignore-config --no-plugin-dirs --version
```

On Windows use `py -3 -m venv .venv` and the executables in `.venv\Scripts`. Use the installed executable path in subsequent commands. Standalone builds do not need a separate Python installation for the CLI.

| Symptom | Next check |
| --- | --- |
| No merge, conversion or clipping | Verify both `ffmpeg -version` and `ffprobe -version`. Install the binaries from a trusted distribution. |
| YouTube challenge or missing formats | Check [EJS requirements](https://github.com/yt-dlp/yt-dlp/wiki/EJS), matching yt-dlp-ejs and a supported runtime such as Deno. Prefer locally installed components. |
| Unknown option | Compare local help with the CLI index and deprecated aliases. Update through the original installer only with approval. |
| 401 or login required | Stop and establish authorized access. If requested, use a dedicated browser profile via --cookies-from-browser locally. Never ask for cookie values or passwords in chat. |
| 403, 429 or expired stream | Check the original page, availability and rate limits. Avoid repeated retries. |
| TLS failure | Check clock, CA store and authorized proxy. Keep verification enabled. |
| Unsupported URL | Check --list-extractors and the current stable release. A matching extractor does not guarantee availability. |

For advanced cases search the CLI index for network, authentication, extractor arguments, aliases or post-processing. Check [site-specific arguments](https://github.com/yt-dlp/yt-dlp#extractor-arguments) against the installed release. Treat external downloaders, --exec, --netrc-cmd, plugin directories and arbitrary postprocessor arguments as code execution boundaries. Review any explicit configuration before use. Avoid sharing raw verbose output.
