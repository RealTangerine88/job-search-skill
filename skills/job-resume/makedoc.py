#!/usr/bin/env python3
"""Turn a resume or cover letter written in Markdown into a Word file (and a PDF).

  python3 makedoc.py resume-stripe.md                 writes resume-stripe.docx
  python3 makedoc.py resume-stripe.md --pdf           and resume-stripe.pdf, if it can

Markdown it understands: '# Name' (the big line at the top), '## Section',
'- bullet', '**bold**', and plain paragraphs. Margins and type are set so a
normal resume fits on one page.

The Word file needs nothing installed. The PDF needs LibreOffice (soffice);
without it, open the .docx and choose Save as PDF.
Plain Python 3.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from xml.sax.saxutils import escape

FONT = "Calibri"

TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>"""

RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>"""

DOC_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

STYLES = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults>
 <w:rPrDefault><w:rPr><w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:cs="{FONT}"/><w:sz w:val="21"/></w:rPr></w:rPrDefault>
 <w:pPrDefault><w:pPr><w:spacing w:after="60" w:line="252" w:lineRule="auto"/></w:pPr></w:pPrDefault>
</w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/>
 <w:pPr><w:spacing w:after="40"/></w:pPr><w:rPr><w:b/><w:sz w:val="36"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/>
 <w:pPr><w:keepNext/><w:spacing w:before="180" w:after="60"/><w:pBdr><w:bottom w:val="single" w:sz="4" w:space="1" w:color="999999"/></w:pBdr><w:outlineLvl w:val="0"/></w:pPr>
 <w:rPr><w:b/><w:caps/><w:sz w:val="22"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="ListBullet"><w:name w:val="List Bullet"/><w:basedOn w:val="Normal"/>
 <w:pPr><w:spacing w:after="30"/><w:ind w:left="360" w:hanging="220"/></w:pPr></w:style>
</w:styles>"""


def runs(text):
    """Inline **bold** into Word runs; everything else is plain text."""
    out = []
    for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", text)):
        if not part:
            continue
        part = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1 (\2)", part)  # links as text
        part = part.replace("`", "")
        bold = "<w:rPr><w:b/></w:rPr>" if i % 2 else ""
        out.append(f'<w:r>{bold}<w:t xml:space="preserve">{escape(part)}</w:t></w:r>')
    return "".join(out)


def para(text, style=None):
    ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
    return f"<w:p>{ppr}{runs(text)}</w:p>"


def body(md):
    out, buf = [], []

    def flush():
        if buf:
            out.append(para(" ".join(buf)))
            buf.clear()

    for line in md.splitlines():
        s = line.strip()
        if not s:
            flush()
            continue
        if s.startswith("(") and s.endswith(")") and "made-up" in s.lower():
            continue  # the note on the example file stays out of a real resume
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            flush()
            out.append(para(m.group(2), "Title" if len(m.group(1)) == 1 else "Heading1"))
            continue
        m = re.match(r"^([-*•]|\d+[.)])\s+(.*)$", s)
        if m:
            flush()
            out.append(para("•\t" + m.group(2), "ListBullet"))
            continue
        buf.append(s)
    flush()
    return "".join(out)


def docx(md, path):
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
           + body(md) +
           '<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
           '<w:pgMar w:top="864" w:right="936" w:bottom="864" w:left="936" w:header="0" w:footer="0" w:gutter="0"/>'
           '</w:sectPr></w:body></w:document>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", TYPES)
        z.writestr("_rels/.rels", RELS)
        z.writestr("word/_rels/document.xml.rels", DOC_RELS)
        z.writestr("word/document.xml", doc)
        z.writestr("word/styles.xml", STYLES)


def pdf(path):
    office = shutil.which("soffice") or shutil.which("libreoffice")
    mac = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    if not office and os.path.exists(mac):
        office = mac
    if not office:
        return None
    out = os.path.dirname(os.path.abspath(path))
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([office, f"-env:UserInstallation=file://{prof}", "--headless", "--convert-to", "pdf",
                        "--outdir", out, path], check=False, capture_output=True, timeout=180)
    p = os.path.splitext(path)[0] + ".pdf"
    return p if os.path.exists(p) else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("markdown")
    ap.add_argument("--out", default="", help="the .docx to write (default: next to the .md)")
    ap.add_argument("--pdf", action="store_true", help="also make a PDF (needs LibreOffice)")
    a = ap.parse_args()
    with open(a.markdown, encoding="utf-8") as f:
        md = f.read()
    out = a.out or os.path.splitext(a.markdown)[0] + ".docx"
    docx(md, out)
    print(f"wrote {out}")
    if a.pdf:
        p = pdf(out)
        print(f"wrote {p}" if p else "No LibreOffice here, so no PDF: open the .docx and choose Save as PDF.")
    words = len(re.findall(r"\b\w+\b", md))
    if words > 650:
        print(f"{words} words: that's likely more than one page. Cut the oldest or weakest lines.")


if __name__ == "__main__":
    sys.exit(main())
