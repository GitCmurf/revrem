"""Extract the tagged release's notes before publishing packages."""

import os
import re
from datetime import date
from pathlib import Path


def release_notes(tag: str, changelog: str) -> str:
    version = tag.removeprefix("v").replace("-rc", "rc")
    match = re.search(
        rf"^## \[{re.escape(version)}\].*?(?=^## \[|\Z)", changelog, re.M | re.S
    )
    if "rc" in version:
        return match.group().strip() if match else f"Release {tag}."

    notes = match.group().strip() if match else ""
    heading, _, body = notes.partition("\n")
    dated = re.fullmatch(rf"## \[{re.escape(version)}\] - " r"(\d{4}-\d{2}-\d{2})", heading)
    if not dated or not body.strip():
        raise SystemExit(f"CHANGELOG.md needs dated, nonempty release notes for {tag}")
    try:
        date.fromisoformat(dated[1])
    except ValueError as exc:
        raise SystemExit(f"Invalid date in CHANGELOG.md for {tag}") from exc
    return notes


if __name__ == "__main__":
    notes = release_notes(os.environ["GITHUB_REF_NAME"], Path("CHANGELOG.md").read_text("utf-8"))
    Path("release-notes.md").write_text(notes + "\n", encoding="utf-8")
