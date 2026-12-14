"""P1-04's open test game (examples/lantern-moth): assets build, the game reads its own text, and the
README's dogfood commands run as written, ending in an export whose traps verify."""
from __future__ import annotations

import json
import re
import shlex
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from indieward import cli, timestamp, verify

EXAMPLE = Path(__file__).resolve().parents[1] / "examples" / "lantern-moth"
URL = "https://teststudio.itch.io/lantern-moth"


def _readme_commands() -> list[str]:
    """Every `indieward ...` line inside the README's code blocks."""
    blocks = re.findall(r"```powershell\n(.*?)```", (EXAMPLE / "README.md").read_text("utf-8"), re.S)
    return [ln.strip() for b in blocks for ln in b.splitlines() if ln.strip().startswith("indieward ")]


def test_game_only_reads_text_keys_that_exist():
    js = (EXAMPLE / "game" / "game.js").read_text("utf-8")
    table = json.loads((EXAMPLE / "game" / "locale" / "en.json").read_text("utf-8"))
    used = set(re.findall(r't\("([a-z]+\.[a-z]+)"\)', js))
    assert used and used <= set(table), used - set(table)
    assert 'src="game.js"' in (EXAMPLE / "game" / "index.html").read_text("utf-8")


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    root = tmp_path_factory.mktemp("lm") / "lantern-moth"
    shutil.copytree(EXAMPLE, root, ignore=shutil.ignore_patterns("assets", "media", "export"))
    args = [sys.executable, str(root / "make_assets.py"), "--trailer-seconds", "2"]
    if not shutil.which("ffmpeg"):
        args.append("--no-trailer")
    subprocess.run(args, check=True, capture_output=True)
    return root


def test_assets_and_export(built):
    for rel in ("game/assets/art/night.png", "game/assets/art/moth.png", "game/assets/art/lamp.png",
                "game/assets/audio/theme.wav", "media/cover.png"):
        assert (built / rel).is_file(), rel
    subprocess.run([sys.executable, str(built / "export.py")], check=True, capture_output=True)
    names = zipfile.ZipFile(built / "export" / "lantern-moth-web.zip").namelist()
    assert "index.html" in names and "locale/en.json" in names and "assets/audio/theme.wav" in names


def test_readme_dogfood_commands_end_in_a_verified_build(built, local_tsa, monkeypatch, capsys):
    commands = _readme_commands()
    assert any(c.startswith("indieward register") for c in commands)
    assert any(c.startswith("indieward traps inject") and c.endswith("--apply") for c in commands)
    monkeypatch.chdir(built)
    monkeypatch.setattr(timestamp, "http_post", local_tsa["post"])

    def run(line: str):
        capsys.readouterr()
        argv = shlex.split(line)[1:]  # drop the leading `indieward`
        assert cli.main(["--json", *argv]) in (0, None), line
        return json.loads(capsys.readouterr().out or "null")

    code = run('indieward init --name "Lantern Moth" --creator "Test Studio"')["verification_code"]
    page = f'<div class="formatted_description"><p>{code}</p></div><div class="game_comments_widget"></div>'
    monkeypatch.setattr(verify, "http_get", lambda url, timeout=20.0: (200, page.encode()))
    run(f"indieward verify page --store itch --url {URL}")

    if not (built / "media" / "trailer.mp4").exists():
        commands = [c for c in commands if "trailer.mp4" not in c]
    build_id = None
    for line in commands:
        if "<build id>" in line:
            line = line.replace("<build id>", build_id)
        out = run(line)
        if line.startswith("indieward traps new"):
            build_id = out["build_id"]

    added = set(json.loads((built / "game" / "locale" / "en.json").read_text("utf-8")))
    assert len(added) > 15  # trap keys were added next to the game's own
    subprocess.run([sys.executable, str(built / "export.py")], check=True, capture_output=True)
    res = run(f"indieward build register --build {build_id} export/lantern-moth-web")
    assert res["ok"] and res["found"] >= 3, res
    assert run("indieward cert")  # README step 7
