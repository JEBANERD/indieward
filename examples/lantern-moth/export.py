"""Export Lantern Moth for the web: copy game/ to export/lantern-moth-web/ and zip it for itch.io.

    python export.py

The zip is what you upload to itch.io (Kind of project: HTML). Run `indieward build register`
on export/lantern-moth-web/ (or the zip) after each export.
"""
from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent


def export() -> Path:
    src, out = HERE / "game", HERE / "export" / "lantern-moth-web"
    if not (src / "assets" / "art" / "night.png").is_file():
        raise SystemExit("No art yet: run `python make_assets.py` first.")
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(src, out)
    zpath = out.with_suffix(".zip")
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(out.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(out).as_posix())  # index.html at the zip root, as itch.io wants
    print(f"Exported {out} and {zpath}")
    return zpath


if __name__ == "__main__":
    export()
