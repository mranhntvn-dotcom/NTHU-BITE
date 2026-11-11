"""Build the English speaking documents with Python's standard library only.

Run from any directory: python <path-to-this-file>.
HTML files can be printed to PDF, or use print_pdfs.cjs with the existing
Playwright installation. This script never writes to the source PowerPoint.
"""

from collections import Counter
from hashlib import sha256
from html import escape
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[2]
DATA = json.loads((ROOT / "script.json").read_text(encoding="utf-8"))
DECK = REPO / DATA["deck"]
PAGES = {
    "Ruan Jin Ying": [[1, 2, 3], [4, 14, 15], [27, 31, 34, 35]],
    "Zhang Ming Zhi": [[16, 17, 18], [19, 20, 21], [28, 29, 32]],
    "Lee Zhong Zhe": [[22, 23, 24], [25, 26], [30, 33]],
}
INTRO = (
    "Read the speech only. Bracketed directions are private. "
    "One operator controls the deck throughout. "
    "Follow the visible slide number; later turns are included below."
)
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def label(block):
    if "through" in block:
        return f"Slides {block['slide']:02}-{block['through']:02}"
    return f"Slide {block['slide']:02}"


def paragraph(text, size=36, bold=False, color="181818", after=150, before=0):
    """OOXML font sizes use half points; spacing uses twentieths of a point."""
    return (
        '<w:p><w:pPr><w:keepLines/>'
        f'<w:spacing w:before="{before}" w:after="{after}" '
        'w:line="300" w:lineRule="auto"/></w:pPr><w:r><w:rPr>'
        '<w:rFonts w:ascii="Arial" w:hAnsi="Arial"/>'
        f'<w:sz w:val="{size}"/><w:color w:val="{color}"/>'
        + ('<w:b/>' if bold else '')
        + '</w:rPr><w:t xml:space="preserve">'
        + escape(text)
        + '</w:t></w:r></w:p>'
    )


def docx(person, pages, target):
    parts = []
    for index, page in enumerate(pages):
        if index:
            parts.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')
        parts.append(paragraph(person["name"], 48, True, after=70))
        parts.append(paragraph(f"NTHU BITE | English speaking script | {index + 1} / 3", 21, color="666666"))
        if index == 0:
            parts.append(paragraph(INTRO, 21, color="555555", after=180))
        for block in page:
            parts.append(paragraph(f"{label(block)} | {block['title']}", 26, True, color="833AB4", before=120))
            if block["speech"]:
                parts.append(paragraph(block["speech"]))
            else:
                parts.append(paragraph("[NO SPEAKING - AUTOMATIC SLIDES]", 28, True, color="833AB4"))
            parts.append(paragraph(f"[{block['cue']}]", 21, color="555555", after=170))
    body = ''.join(parts)
    document = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{W}"><w:body>{body}'
        '<w:sectPr><w:pgSz w:w="11906" w:h="16838"/>'
        '<w:pgMar w:top="850" w:right="1000" w:bottom="850" w:left="1000" '
        'w:header="0" w:footer="0" w:gutter="0"/></w:sectPr>'
        '</w:body></w:document>'
    )
    types = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '</Types>'
    )
    relationships = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '</Relationships>'
    )
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", types)
        archive.writestr("_rels/.rels", relationships)
        archive.writestr("word/document.xml", document)


CSS = """
* { box-sizing: border-box; }
body { margin: 0; background: #f4f4f4; color: #181818; font-family: Arial, sans-serif; }
.sheet { max-width: 794px; margin: 22px auto; padding: 38px 56px; background: white; }
h1 { font-size: 28px; line-height: 1.1; margin: 0 0 8px; }
.meta { color: #666; font-size: 13px; margin: 0 0 16px; }
.intro { font-size: 14px; line-height: 1.4; color: #555; }
article { margin: 22px 0 0; break-inside: avoid; }
h2 { font-size: 16px; line-height: 1.25; color: #833ab4; margin: 0 0 10px; }
.speech { font-size: 24px; line-height: 1.38; margin: 0 0 12px; }
.cue { color: #555; font-size: 14px; line-height: 1.35; margin: 0; }
.silent { color: #833ab4; font-size: 19px; font-weight: bold; }
@media (max-width: 600px) {
  .sheet { margin: 0; padding: 24px 20px; border-bottom: 1px solid #ddd; }
  .speech { font-size: 24px; }
}
@page { size: A4; margin: 14mm 18mm; }
@media print {
  body { background: white; }
  .sheet { margin: 0; padding: 0; max-width: none; break-after: page; }
  .sheet:last-child { break-after: auto; }
  h1 { font-size: 24pt; }
  .meta { font-size: 10.5pt; }
  .intro, .cue { font-size: 10.5pt; }
  .speech { font-size: 18pt; line-height: 1.3; }
  h2 { font-size: 13pt; }
  article { margin-top: 18px; }
}
"""


def html(person, pages):
    sheets = []
    for index, page in enumerate(pages):
        cards = []
        for block in page:
            cards.append(
                f'<article data-slide="{block["slide"]}">'
                f'<h2>{escape(label(block))} | {escape(block["title"])}</h2>'
                + (f'<p class="speech">{escape(block["speech"])}</p>' if block["speech"] else
                   '<p class="silent">[NO SPEAKING - AUTOMATIC SLIDES]</p>')
                + f'<p class="cue">[{escape(block["cue"])}]</p></article>'
            )
        sheets.append(
            f'<section class="sheet"><h1>{escape(person["name"])}</h1>'
            f'<p class="meta">NTHU BITE | English speaking script | {index + 1} / 3</p>'
            + (f'<p class="intro">{INTRO}</p>' if index == 0 else '')
            + ''.join(cards) + '</section>'
        )
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{escape(person["name"])} - NTHU BITE script</title>'
        f'<style>{CSS}</style></head><body><main>{"".join(sheets)}</main></body></html>'
    )


def main():
    with ZipFile(DECK) as archive:
        slide_count = sum(
            name.startswith("ppt/slides/slide") and name.endswith(".xml")
            and "/_rels/" not in name for name in archive.namelist()
        )
    assert slide_count == 35, "Review script mapping if the deck roster changes."
    covered = [
        number for block in DATA["blocks"]
        for number in range(block["slide"], block.get("through", block["slide"]) + 1)
    ]
    assert covered == list(range(1, 36)), "Slide coverage must be exact and ordered."
    counts = Counter()
    for person in DATA["presenters"]:
        blocks = {b["slide"]: b for b in DATA["blocks"] if b["speaker"] == person["name"]}
        pages = [[blocks[number] for number in page] for page in PAGES[person["name"]]]
        assert sorted(blocks) == sorted(number for page in PAGES[person["name"]] for number in page)
        md = [f'# {person["name"]} - NTHU BITE speaking script', INTRO, f'Your turns: {person["turns"]}.']
        for page in pages:
            for block in page:
                md.extend([f'## {label(block)} - {block["title"]}', block["speech"] or '[NO SPEAKING - AUTOMATIC SLIDES]', f'[{block["cue"]}]'])
                counts[person["name"]] += len(block["speech"].split())
        stem = ROOT / person["file"]
        stem.with_suffix(".md").write_text('\n\n'.join(md) + '\n', encoding="utf-8")
        stem.with_suffix(".html").write_text(html(person, pages), encoding="utf-8")
        docx(person, pages, stem.with_suffix(".docx"))
        with ZipFile(stem.with_suffix(".docx")) as archive:
            assert archive.testzip() is None
            document = ET.fromstring(archive.read("word/document.xml"))
            text = [node.text for node in document.findall(f'.//{{{W}}}t')]
            assert all(block["speech"] in text for block in blocks.values() if block["speech"])
    total = sum(counts.values())
    stats = {
        "deck": DATA["deck"], "deck_sha256": sha256(DECK.read_bytes()).hexdigest(),
        "slides": slide_count, "spoken_blocks": 24, "automatic_silent_slides": [*range(4, 14), 34],
        "word_count_method": "Whitespace-separated spoken words only; excludes headings and cues.",
        "spoken_words": total, "words_by_speaker": dict(counts),
        "planning_seconds": {
            "speech_at_120_wpm": round(total / 2, 1),
            "speech_at_125_wpm": round(total / 125 * 60, 1),
            "showcase_allowance": 28.3, "logo_allowance": 1,
            "handoff_and_pause_allowance": 20,
            "total_at_120_wpm": round(total / 2 + 28.3 + 1 + 20, 1),
            "total_at_125_wpm": round(total / 125 * 60 + 28.3 + 1 + 20, 1),
        },
        "live_rehearsal": "Not run; estimates are not measured speaker timing.",
        "pptx_modified": False,
    }
    (ROOT / "script-stats.json").write_text(json.dumps(stats, indent=2) + '\n', encoding="utf-8")
    rows = [
        '# Operator cues',
        'Keep this table private. One operator controls all slides. Advance after the final spoken words, except in the automatic sections. These are cues, not extra speech.',
        '| Slide | Speaker | Final spoken words / action | Next |',
        '| --- | --- | --- | --- |',
    ]
    for index, block in enumerate(DATA["blocks"]):
        ending = ' '.join(block["speech"].split()[-7:]) if block["speech"] else 'NO SPEAKING / NO CLICK; wait for automatic advance'
        following = DATA["blocks"][index + 1] if index + 1 < len(DATA["blocks"]) else None
        next_step = f'Slide {following["slide"]}: {following["speaker"]}' if following else 'Hold slide 35 for questions'
        if block["slide"] == 3:
            next_step = 'Click once to 4; no clicks through 13'
        elif block["slide"] == 33:
            next_step = 'Click once to 34; wait for 35 / Ruan'
        rows.append(f'| {label(block)} | {block["speaker"]} | {ending} | {next_step} |')
    (ROOT / "OPERATOR-CUES.md").write_text('\n\n'.join(rows[:2]) + '\n\n' + '\n'.join(rows[2:]) + '\n', encoding="utf-8")
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
