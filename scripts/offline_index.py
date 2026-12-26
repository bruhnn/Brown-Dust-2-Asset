import argparse
import hashlib
import json
from pathlib import Path

CATEGORIES = {
    "characters": ["spine-4.2/char"],
    "cutscenes": ["spine-4.2/cutscenes"],
    "datings": ["spine-4.2/illust/illust_dating"],
    "illustrations": ["spine-4.2/illust/illust_special", "spine-4.2/illust/illust_talk"],
    "minigames": ["spine-4.2/misc"],
    "thumbnails": ["ui/illust"],
    "novelBackgrounds": ["ui/novel_background"],
    "gameBackgrounds": ["backgrounds/cutscene"],
    "datingAudio": ["audio/dating"],
    "cutsceneAudio": ["audio/cutscene"],
}


def list_files(root, folders):
    for folder in folders:
        for path in sorted((root / folder).rglob("*")):
            if path.is_file() and not path.name.startswith("."):
                yield path


def file_entry(root, path):
    data = path.read_bytes()
    entry = [path.relative_to(root).as_posix(), len(data), hashlib.sha256(data).hexdigest()]

    return json.dumps(entry, ensure_ascii=False, separators=(",", ":"))


def category_block(root, name, folders):
    entries = [file_entry(root, path) for path in list_files(root, folders)]

    if not entries:
        raise SystemExit(f"{name}: no files found")

    print(f"{name}: {len(entries)} files")

    files = ",\n      ".join(entries)
    return f'    {{"id": "{name}", "files": [\n      {files}\n    ]}}'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent.parent)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    root = args.root.resolve()
    output = args.output or root / "offline-index.json"

    blocks = [category_block(root, name, folders) for name, folders in CATEGORIES.items()]
    categories = ",\n".join(blocks)
    output.write_text(f'{{\n  "version": 1,\n  "categories": [\n{categories}\n  ]\n}}\n', encoding="utf-8")


if __name__ == "__main__":
    main()
