#!/usr/bin/env python3
"""Fail if production output leaks review/approval status metadata or banners."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
HTML_FILES = [ROOT / "index.html", ROOT / "menu/index.html", ROOT / "visit/index.html", ROOT / "404.html"]
JS_FILES = sorted((ROOT / "assets").glob("index-*.js"))


BANNED = re.compile(
    r"private review|approvals? pending|private concept|media and prices not cleared|"
    r"being confirmed|часы работы уточняются|цены уточняются|"
    r"reviewSuffix|production_approved|alt_text_approved|filename_status_cleared|"
    r"generated_review_only|official_public_needs_confirmation|third_party_permission_required|"
    r"приватн|жд[её]м подтвержден|не утвержден|подтвержд[её]нные владельцем",
    re.IGNORECASE,
)


def main() -> None:
    failures: list[str] = []
    for path in [*HTML_FILES, *JS_FILES]:
        text = path.read_text()
        hits = sorted({match.group(0) for match in BANNED.finditer(text)})
        if hits:
            failures.append(f"{path.relative_to(ROOT)}: banned status markers {hits}")


    for path in HTML_FILES:
        text = path.read_text()
        official = text.count('src="https://inkindscript.com/inkind.js"')
        legacy = text.count("app.inkind.com/inkind.js")
        if official != 1 or legacy:
            failures.append(
                f"{path.relative_to(ROOT)}: official InKind loaders={official}, legacy loaders={legacy}"
            )

    if failures:
        raise SystemExit("\n".join(failures))
    print("PASS: no production review/approval statuses; one official InKind loader per route")


if __name__ == "__main__":
    main()
