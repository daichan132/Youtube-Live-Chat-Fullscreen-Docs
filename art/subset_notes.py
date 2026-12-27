# /// script
# requires-python = ">=3.10"
# dependencies = ["fonttools", "brotli"]
# ///
"""Keep only the letters used by the short, handwritten drag hints."""

import json
from pathlib import Path
from shutil import copyfile

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
LOCALES = ROOT / "src/i18n/locales"


def build_note(package, source, filename, text, weight=None):
    directory = ROOT / "node_modules" / package
    font = TTFont(directory / "files" / source)
    if weight:
        font = instantiateVariableFont(font, {"wght": weight})
    options = subset.Options()
    options.hinting = False
    options.layout_features = ["kern", "liga", "ccmp"]
    selection = subset.Subsetter(options=options)
    selection.populate(text=text)
    selection.subset(font)
    font.flavor = "woff2"
    font.save(ROOT / "src/assets" / filename)
    name = package.split("/")[-1].title()
    copyfile(directory / "LICENSE", ROOT / "public" / f"{name}-OFL.txt")


hints = {f.stem: json.loads(f.read_text())["ui"]["move"] for f in LOCALES.glob("*.json")}
build_note(
    "@fontsource-variable/caveat", "caveat-latin-wght-normal.woff2", "note.woff2", " ".join(hints.values()), 575
)
build_note("@fontsource/yomogi", "yomogi-japanese-400-normal.woff2", "note-ja.woff2", hints["ja"])
