#!/usr/bin/env python3
"""Check local links, skill entrypoints, case records and media attribution. No network."""
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
errors = []


def require(condition, message):
    if not condition:
        errors.append(message)


def load_json(relative):
    try:
        return json.loads((ROOT / relative).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        errors.append(f"{relative}: {exc}")
        return {}


def main():
    for md in ROOT.rglob("*.md"):
        content = md.read_text(encoding="utf-8")
        # Repository Markdown uses ordinary inline links; skip fenced usage examples.
        without_code = re.sub(r"```.*?```", "", content, flags=re.S)
        for target in re.findall(r"\]\(([^)]+)\)", without_code):
            target = target.strip().strip("<>")
            if "://" in target or target.startswith(("#", "mailto:")):
                continue
            local = unquote(target.split("#")[0])
            resolved = (md.parent / local).resolve()
            require(resolved.is_relative_to(ROOT), f"Link escapes repo: {md.relative_to(ROOT)} -> {target}")
            require(resolved.exists(), f"Broken link: {md.relative_to(ROOT)} -> {target}")
    skills = list((ROOT / "skills").glob("*/SKILL.md"))
    require(len(skills) == 2, "Expected two skill entrypoints")
    for skill in skills:
        text = skill.read_text(encoding="utf-8")
        match = re.match(r"\A---\n(.*?)\n---\n", text, flags=re.S)
        require(bool(match), f"Missing frontmatter: {skill.parent.name}")
        if match:
            fields = match.group(1)
            require(f"name: {skill.parent.name}\n" in fields + "\n", f"Skill name mismatch: {skill.parent.name}")
            require(bool(re.search(r"^description: .+", fields, re.M)), f"Missing description: {skill.parent.name}")
    case_data = load_json("data/films.json")
    films = case_data.get("films", [])
    ids = [film.get("id") for film in films]
    require(len(films) == 14 and len(set(ids)) == 14, "Expected 14 distinct film records")
    by_id = {film.get("id"): film for film in films}
    for film in films:
        for key in ("id", "title", "creator", "source_url", "award", "evidence_status", "observations", "interpretation", "limits", "transfer_question"):
            require(bool(film.get(key)), f"Missing {key} in {film.get('id')}")
        require(film.get("evidence_status") == "visual-sampling-no-complete-audio-review", f"Unexpected coverage: {film.get('id')}")
        for obs in film.get("observations", []):
            require(isinstance(obs.get("time_seconds"), (int, float)) and obs["time_seconds"] >= 0,
                    f"Invalid time: {film.get('id')}")
            require(bool(obs.get("visible")), f"Missing visible observation: {film.get('id')}")
    credits = load_json("assets/credits.json").get("assets", [])
    registered = [asset.get("file") for asset in credits]
    actual = {str(p.relative_to(ROOT)) for p in (ROOT / "assets/films").iterdir()
              if p.is_file() and p.name != "README.md"}
    require(len(registered) == len(set(registered)), "Duplicate asset entries")
    require(set(registered) == actual, "Media files and attribution registry differ")
    for asset in credits:
        file = ROOT / asset.get("file", "missing")
        film = by_id.get(asset.get("film_id"), {})
        require(bool(film), f"Unknown film for {file.name}")
        require(asset.get("source_url") == film.get("source_url"), f"Source mismatch: {file.name}")
        require(asset.get("creator") == film.get("creator"), f"Creator mismatch: {file.name}")
        require("excluded from MIT" in asset.get("license", ""), f"Missing rights scope: {file.name}")
        require(bool(asset.get("timestamps_seconds")), f"Missing times: {file.name}")
        if file.is_file():
            require(file.stat().st_size == asset.get("bytes"), f"Stale media metadata: {file.name}")
            if file.suffix == ".gif":
                require(file.stat().st_size < 1024 * 1024, f"GIF exceeds 1 MiB: {file.name}")
                require(file.read_bytes()[:6] in (b"GIF87a", b"GIF89a"), f"Invalid GIF header: {file.name}")
    # Full source films and common private credentials must not be in the public project tree.
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        require(path.suffix.lower() not in {".mp4", ".mov", ".mkv", ".pem", ".key"},
                f"Unexpected publication file: {path.relative_to(ROOT)}")
        require(path.name != ".env" and not path.name.startswith(".env."), f"Private config: {path.relative_to(ROOT)}")
    if errors:
        print("\n".join("FAIL: " + e for e in errors))
        return 1
    print(f"OK: {len(skills)} skills, {len(films)} films, {len(actual)} attributed media files, local links valid.")
    print("Structural checks only: no claim of audiovisual accuracy or independent skill evaluation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
