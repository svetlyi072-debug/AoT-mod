r"""Сборка мода «Египтяне»: egyptians\ → egyptians.zip.

Перед сборкой проверяет, что mod.json читается как JSON и на месте картинка фракции.
Запуск из любой папки: python source\egyptians\build_mod.py
"""
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "egyptians"
OUT = ROOT / "egyptians.zip"

manifest = json.loads((SRC / "mod.json").read_text(encoding="utf-8"))
assert manifest["id"] == "egyptians"
for faction in manifest.get("factions", []):
    preview = faction.get("preview")
    if preview and not preview.startswith("res://"):
        assert (SRC / preview).exists(), f"нет картинки фракции: {preview}"

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(SRC.rglob("*")):
        if f.is_file():
            z.write(f, "egyptians/" + f.relative_to(SRC).as_posix())

print(f"мод: {OUT} ({OUT.stat().st_size / 1024:.0f} КБ)")
