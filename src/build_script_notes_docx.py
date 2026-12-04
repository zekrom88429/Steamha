#!/usr/bin/env python3
"""Build a script/notes companion document from the finalized deck."""

from pathlib import Path
import re
from pptx import Presentation
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
DECK = ROOT / "deliverables" / "PPT_11_Slides_and_Script.pptx"
OUT = ROOT / "deliverables" / "PPT_11_Slides_and_Script.docx"

prs = Presentation(DECK)
doc = Document()

section = doc.sections[0]
section.top_margin = Inches(0.72)
section.bottom_margin = Inches(0.72)
section.left_margin = Inches(0.8)
section.right_margin = Inches(0.8)

styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Avenir Next"
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(5)

# Title page
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("PPT Script and Speaker Notes")
r.bold = True
r.font.size = Pt(25)
r.font.color.rgb = RGBColor(23, 63, 95)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("11 slides · approximately 10–12 minutes · two speakers")
r.font.size = Pt(12)
r.font.color.rgb = RGBColor(102, 119, 137)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("CDS3004 Data Mining · Steam Top-1000 project")
r.font.size = Pt(11)
r.bold = True

doc.add_page_break()

total_seconds = 0
for index, slide in enumerate(prs.slides, start=1):
    texts = [
        shape.text.strip()
        for shape in slide.shapes
        if hasattr(shape, "text") and shape.text.strip()
    ]
    if not texts:
        continue
    slide_title = texts[0]

    heading = doc.add_paragraph()
    heading.paragraph_format.space_before = Pt(10)
    run = heading.add_run(f"Slide {index:02d} — {slide_title}")
    run.bold = True
    run.font.size = Pt(15)
    run.font.color.rgb = RGBColor(23, 63, 95)

    notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
    speaker_match = re.search(r"SPEAKER\s+([AB])\s*\|\s*TARGET\s+(\d+)\s+SECONDS", notes)
    speaker = speaker_match.group(1) if speaker_match else "?"
    seconds = int(speaker_match.group(2)) if speaker_match else 0
    total_seconds += seconds

    meta = doc.add_paragraph()
    mrun = meta.add_run(f"Speaker {speaker} · Target: {seconds} seconds")
    mrun.bold = True
    mrun.font.size = Pt(10)
    mrun.font.color.rgb = RGBColor(230, 126, 34)

    body = re.sub(r"^SPEAKER\s+[AB]\s*\|\s*TARGET\s+\d+\s+SECONDS\s*\n?", "", notes).strip()
    if body:
        for paragraph in [part.strip() for part in body.split("\n\n") if part.strip()]:
            pp = doc.add_paragraph(paragraph)
            pp.paragraph_format.left_indent = Inches(0.18)
            pp.paragraph_format.space_after = Pt(4)

    if index < len(prs.slides):
        doc.add_paragraph("")

# Closing timing table
doc.add_page_break()
p = doc.add_paragraph()
r = p.add_run("Timing summary")
r.bold = True
r.font.size = Pt(18)
r.font.color.rgb = RGBColor(23, 63, 95)

table = doc.add_table(rows=1, cols=2)
table.style = "Light Grid Accent 1"
hdr = table.rows[0].cells
hdr[0].text = "Item"
hdr[1].text = "Value"
rows = [
    ("Total target time", f"{total_seconds // 60} min {total_seconds % 60} sec"),
    ("Speaker A", "Slides 1–6"),
    ("Speaker B", "Slides 7–11"),
    ("Slide count", str(len(prs.slides))),
]
for a, b in rows:
    cells = table.add_row().cells
    cells[0].text = a
    cells[1].text = b

doc.save(OUT)
print(f"Saved: {OUT}")
print(f"Slides: {len(prs.slides)} | target seconds: {total_seconds}")
