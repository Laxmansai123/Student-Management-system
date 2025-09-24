import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn

REPORT_MD = Path(__file__).parent / 'REPORT.md'
OUTPUT_DOCX = Path(__file__).parent / 'REPORT.docx'

HEADING_STYLE_MAP = {
    1: 'Heading 1',
    2: 'Heading 2',
    3: 'Heading 3',
    4: 'Heading 4',
}

SCREENSHOT_PATTERN = re.compile(r"\[Screenshot Placeholder\s*(\d+):\s*(.*?)\]")
CODE_BLOCK_DELIM = '```'


def is_numbered_heading(line: str):
    """Return (level, text) if line starts with a numeric heading like '8.3.1 Title', else None.
       Level equals number of dot-separated numeric parts (e.g., '8.3.1' -> 3)."""
    m = re.match(r"^(\d+(?:\.\d+)*)\s+(.+)$", line.strip())
    if not m:
        return None
    numbering, text = m.groups()
    # Validate numbering format like 1 or 1.2 or 1.2.3
    if not all(part.isdigit() for part in numbering.split('.')):
        return None
    level = len(numbering.split('.'))
    return level, f"{numbering} {text.strip()}"


def add_title_page(document: Document):
    # The report already contains title content; we keep content order from REPORT.md.
    # This function can adjust default font/spacing for the entire document.
    styles = document.styles
    for style_name in ['Normal']:
        style = styles[style_name]
        style.font.name = 'Calibri'
        style._element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
        style.font.size = Pt(11)

    # Ensure heading styles have appropriate font sizes
    sizes = {1: 16, 2: 14, 3: 12, 4: 11}
    for level, style_name in HEADING_STYLE_MAP.items():
        style = styles[style_name]
        style.font.name = 'Calibri'
        style._element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
        style.font.size = Pt(sizes[level])
        style.paragraph_format.space_before = Pt(6)
        style.paragraph_format.space_after = Pt(3)


def add_screenshot_placeholder(document: Document, match):
    num = match.group(1)
    desc = match.group(2).strip()
    p = document.add_paragraph()
    run = p.add_run(f"[Screenshot {num}] — {desc}\nInsert screenshot here")
    run.italic = True
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # Add some spacing after
    document.add_paragraph()


def add_code_block(document: Document, code_lines):
    # Add code block as preformatted text (monospace look)
    p = document.add_paragraph()
    run = p.add_run('\n'.join(code_lines))
    font = run.font
    font.name = 'Consolas'
    font.size = Pt(10)


def convert_markdown_to_docx(md_path: Path, out_path: Path):
    document = Document()
    add_title_page(document)

    in_code_block = False
    code_buffer = []

    with md_path.open('r', encoding='utf-8') as f:
        for raw_line in f:
            line = raw_line.rstrip('\n')

            # Handle fenced code blocks (```)
            if line.strip().startswith(CODE_BLOCK_DELIM):
                if not in_code_block:
                    in_code_block = True
                    code_buffer = []
                else:
                    # Close code block
                    add_code_block(document, code_buffer)
                    in_code_block = False
                    code_buffer = []
                continue

            if in_code_block:
                code_buffer.append(line)
                continue

            # Screenshot placeholders
            m = SCREENSHOT_PATTERN.search(line)
            if m:
                add_screenshot_placeholder(document, m)
                continue

            # Headings by numeric pattern (1, 1.1, 1.1.1 ...)
            heading = is_numbered_heading(line)
            if heading:
                level, text = heading
                style_name = HEADING_STYLE_MAP.get(level, 'Heading 4')
                document.add_paragraph(text, style=style_name)
                continue

            # Horizontal separators (---)
            if line.strip() == '---':
                # Add some spacing
                document.add_page_break()
                continue

            # Bulleted list items starting with '- '
            if line.strip().startswith('- '):
                p = document.add_paragraph(line.strip()[2:], style=None)
                p.style = document.styles['List Bullet']
                continue

            # Empty lines -> paragraph spacing
            if line.strip() == '':
                document.add_paragraph('')
                continue

            # Default paragraph
            document.add_paragraph(line)

    document.save(out_path)
    print(f"Saved: {out_path}")


if __name__ == '__main__':
    if not REPORT_MD.exists():
        raise SystemExit(f"REPORT.md not found at {REPORT_MD}")
    convert_markdown_to_docx(REPORT_MD, OUTPUT_DOCX)
