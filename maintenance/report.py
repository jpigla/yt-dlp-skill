"""Create or update one bot-owned issue per maintenance category."""
import json
import os
import subprocess
import sys


def api(endpoint, payload=None):
    cmd = ["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/issues" + endpoint]
    if payload is not None:
        cmd += ["--method", "PATCH" if endpoint else "POST", "--input", "-"]
    return json.loads(subprocess.check_output(cmd, text=True, timeout=60,
                      input=json.dumps(payload) if payload else None))


def report(kind, body):
    titles = {"upstream-update": "Review the latest yt-dlp release",
              "validation-failure": "Investigate validation failure",
              "test-failure": "Investigate functional test failure",
              "monitor-failure": "Investigate upstream monitor failure"}
    labels = ["automated-maintenance", kind]
    if kind == "upstream-update":
        if "Added (" in body and "Added (0)" not in body:
            labels.append("feature-gap")
        if "Deprecated options" in body or ("Removed (" in body and "Removed (0)" not in body):
            labels.append("deprecated-option")
    title = "[Maintenance] " + titles[kind]
    issues = api(f"?state=open&labels={kind}&creator=github-actions%5Bbot%5D&per_page=100")
    for issue in issues:
        if issue["user"]["login"] == "github-actions[bot]" and issue["title"] == title and "pull_request" not in issue:
            if issue["body"] != body:
                extras = {label["name"] for label in issue["labels"]} - {"feature-gap", "deprecated-option"}
                api("/" + str(issue["number"]), {"body": body, "labels": sorted(extras.union(labels))})
            return
    api("", {"title": title, "body": body, "labels": labels})


if __name__ == "__main__":
    report(sys.argv[1], sys.stdin.read().strip())
