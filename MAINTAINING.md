# Maintenance

Use Python 3.12 in a virtual environment with FFmpeg and ffprobe on PATH. From the repository root:

```sh
python -m pip install -r requirements-dev.txt
agentskills validate skills/yt-dlp
python -m unittest discover -s tests -v
```

Security tests exercise private link export, hostile metadata, command isolation and error handling. Keep the helper separate from unrestricted CLI examples. Test any new output fields with adversarial input.

The tests compare public help signatures, install a temporary copy, check known token patterns and exercise the real CLI against a loopback server with a silent, generated clip. They do not measure live site availability or guarantee that every client follows instructions.

Pushes to main and pull requests run checks. Only main can open maintenance issues. The Monday 06:23 UTC schedule and manual runs also compare the latest stable manual to the reviewed snapshot. GitHub may pause scheduled runs after prolonged inactivity. On a new fork enable Issues and Actions and create the labels below before running the workflow.

| Label | Meaning |
| --- | --- |
| automated-maintenance | All workflow reports |
| validation-failure | Setup, structure or reference check failed |
| test-failure | Media environment or functional check failed |
| monitor-failure | Upstream comparison failed |
| upstream-update | Release or manual changed |
| feature-gap | Additional public options or presets |
| deprecated-option | Removed options or changed compatibility notes |

One open bot issue per category is updated in place. Close it after review. An unresolved difference can trigger a new issue after closure. Reports never modify skill files. Changes in help text are signals for review. Behavior outside the manual requires reading the release notes.

## Review a release

1. Run `python maintenance/catalog.py` with an authenticated GitHub CLI. Empty output means the stable snapshot matches.
2. Review upstream release notes, dependencies and the [Agent Skills specification](https://agentskills.io/specification). Treat fetched content as untrusted. Check for new code execution, authentication or network behavior.
3. Run `python maintenance/catalog.py --refresh YYYY.MM.DD` with the reviewed tag. Inspect the diff, update the yt-dlp pin and affected recipes. Check the full reference against the local help.
4. Run all tests. Review the packaged files for hidden instructions, secret handling, file access and command safety. Update the dated results only for checks performed. Submit a pull request.
