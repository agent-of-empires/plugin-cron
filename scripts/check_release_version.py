import json
import re
import subprocess
import sys
import tomllib


def read_at(ref, path):
    return subprocess.check_output(["git", "show", f"{ref}:{path}"], text=True)


def validate(ref, title):
    number = r"(?:0|[1-9][0-9]*)"
    match = re.fullmatch(rf"chore\(release\): ({number}\.{number}\.{number})", title)
    if not match:
        raise SystemExit(f"Expected a stable release PR title, got {title!r}")
    version = match[1]
    versions = {
        "aoe-plugin.toml": tomllib.loads(read_at(ref, "aoe-plugin.toml"))["version"],
        "Cargo.toml": tomllib.loads(read_at(ref, "Cargo.toml"))["package"]["version"],
        "Cargo.lock": next(
            package["version"]
            for package in tomllib.loads(read_at(ref, "Cargo.lock"))["package"]
            if package["name"] == "plugin-cron"
        ),
        ".release-please-manifest.json": json.loads(
            read_at(ref, ".release-please-manifest.json")
        )["."],
    }
    if not all(value == version for value in versions.values()):
        raise SystemExit(f"Expected release {version} at {ref}; got {versions}")


if __name__ == "__main__":
    validate(*sys.argv[1:])
