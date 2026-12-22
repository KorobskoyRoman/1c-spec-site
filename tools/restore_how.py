# -*- coding: utf-8 -*-
"""Восстанавливает полный текст «Как решено» из исходных docx, без обрезки многоточием."""
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTES = ROOT / "notes" / "bilety"
DOCX_DIR = Path(r"D:\Downloads\БилетыРешения [sBTClz]")

SECTION_FILE = (
    (re.compile(r"^оперативн\w*\s+уч[её]т\.?$", re.I), "operativnyy-uchet.md"),
    (re.compile(r"^бухгалтерск\w*\s+уч[её]т\.?$", re.I), "buhgalterskiy-uchet.md"),
    (re.compile(r"^периодическ\w*\s+расч[её]т\w*\.?$", re.I), "raschety.md"),
    (re.compile(r"^бизнес[-\s]?процесс\w*\.?$", re.I), "biznes-processy.md"),
    (re.compile(r"^управляем\w*\s+форм\w*\.?$", re.I), "upravlyaemye-formy.md"),
)
SHORT = re.compile(r"^краткое\s+решение", re.I)
DETAIL = re.compile(r"^подробн", re.I)


def docx_paras(path):
    with zipfile.ZipFile(path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    lines = []
    for para in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p"):
        texts = [node.text or "" for node in para.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t")]
        line = "".join(texts).strip()
        if line:
            lines.append(line)
    return lines


def section_file(line):
    if len(line) > 40:
        return ""
    for pattern, filename in SECTION_FILE:
        if pattern.search(line):
            return filename
    return ""


def short_solutions(path):
    lines = docx_paras(path)
    found = {}
    current = ""
    collecting = False
    bucket = []
    for line in lines:
        filename = section_file(line)
        if filename:
            if collecting and current and bucket and current not in found:
                found[current] = bucket
            current = filename
            collecting = False
            bucket = []
            continue
        if SHORT.match(line):
            collecting = True
            bucket = []
            continue
        if collecting and DETAIL.match(line):
            if current and bucket and current not in found:
                found[current] = bucket
            collecting = False
            bucket = []
            continue
        if collecting:
            bucket.append(line)
    if collecting and current and bucket and current not in found:
        found[current] = bucket
    return found


def replace_how(note_path, lines):
    text = note_path.read_text(encoding="utf-8")
    if "## Как решено" not in text:
        return False
    before, rest = text.split("## Как решено", 1)
    after = ""
    marker = "\n## "
    if marker in rest:
        _, tail = rest.split(marker, 1)
        after = marker + tail
    else:
        # keep trailing PDF sentence if it sits after the how paragraph
        leftover = []
        body = rest.strip("\n")
        for paragraph in re.split(r"\n\s*\n", body):
            stripped = paragraph.strip()
            if stripped.startswith("PDF описывает") or stripped.startswith("Ниже то, что реально") or stripped.startswith("В PDF описания"):
                leftover.append(stripped)
        after = ("\n\n" + "\n\n".join(leftover) + "\n") if leftover else "\n"
    block = "## Как решено\n\n" + "\n".join(lines).rstrip() + "\n"
    note_path.write_text(before + block + after, encoding="utf-8")
    return True


def main():
    restored = 0
    missing = []
    for number in range(1, 17):
        docx = DOCX_DIR / f"Билет{number}.docx"
        solutions = short_solutions(docx)
        folder = NOTES / f"bilet-{number:02d}"
        for filename, lines in solutions.items():
            note = folder / filename
            if not note.exists():
                missing.append(f"{note} (no note)")
                continue
            if replace_how(note, lines):
                restored += 1
            else:
                missing.append(f"{note} (no how)")
        for note in folder.glob("*.md"):
            if note.name == "index.md":
                continue
            text = note.read_text(encoding="utf-8")
            if "## Как решено" in text and note.name not in solutions:
                missing.append(f"{note} (no docx short solution)")
    print("restored", restored)
    for item in missing:
        print("skip", item)


if __name__ == "__main__":
    main()
