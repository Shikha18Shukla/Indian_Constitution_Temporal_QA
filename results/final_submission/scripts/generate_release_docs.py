#!/usr/bin/env python
"""Generate the final release DOCX and PDF from the final Markdown manuscript.

Requires python-docx and reportlab (available on the Python 3.10 interpreter).
The Markdown is the single source of truth; both outputs are parsed from it so
they cannot silently diverge.

Usage:
  <python310> generate_release_docs.py
"""
import os
import re

BASE = r'C:\Users\shikh\Desktop\Indian_Constitution_Temporal_QA\results\final_submission\final_integrated_release'
MD = os.path.join(BASE, 'Temporal_RAG_Research_Paper_Final.md')
DOCX = os.path.join(BASE, 'Temporal_RAG_Research_Paper_Final.docx')
PDF = os.path.join(BASE, 'Temporal_RAG_Research_Paper_Final.pdf')

# ----------------------------------------------------------------------------
# LaTeX-to-readable-text conversion (no LaTeX engine is available)
# ----------------------------------------------------------------------------

def _match_brace(s, i):
    """Return index just past the brace group starting at s[i] == '{'."""
    assert s[i] == '{'
    depth = 0
    for j in range(i, len(s)):
        if s[j] == '{':
            depth += 1
        elif s[j] == '}':
            depth -= 1
            if depth == 0:
                return j + 1
    return len(s)


def latex_to_text(s):
    s = s.replace('\\\\', ' ')
    # \frac{a}{b} -> (a) / (b)
    out = []
    i = 0
    while i < len(s):
        m = re.match(r'\\\\?frac', s[i:])
        if s.startswith('\\frac', i):
            j = i + 5
            while j < len(s) and s[j] == ' ':
                j += 1
            if j < len(s) and s[j] == '{':
                k = _match_brace(s, j)
                num = s[j + 1:k - 1]
                while k < len(s) and s[k] == ' ':
                    k += 1
                if k < len(s) and s[k] == '{':
                    l = _match_brace(s, k)
                    den = s[k + 1:l - 1]
                    out.append('(' + latex_to_text(num) + ') / (' + latex_to_text(den) + ')')
                    i = l
                    continue
        # \text{...}
        if s.startswith('\\text', i):
            j = i + 5
            while j < len(s) and s[j] == ' ':
                j += 1
            if j < len(s) and s[j] == '{':
                k = _match_brace(s, j)
                out.append(latex_to_text(s[j + 1:k - 1]))
                i = k
                continue
        # \sqrt{...}
        if s.startswith('\\sqrt', i):
            j = i + 5
            while j < len(s) and s[j] == ' ':
                j += 1
            if j < len(s) and s[j] == '{':
                k = _match_brace(s, j)
                out.append('sqrt(' + latex_to_text(s[j + 1:k - 1]) + ')')
                i = k
                continue
        out.append(s[i])
        i += 1
    s = ''.join(out)
    # simple commands
    repl = {
        '\\times': 'x', '\\cdot': '.', '\\pm': '+/-', '\\le': '<=', '\\leq': '<=',
        '\\ge': '>=', '\\geq': '>=', '\\neq': '!=', '\\in': 'in', '\\notin': 'not in',
        '\\cup': 'union', '\\bigcup': 'union', '\\cap': 'intersection',
        '\\sum': 'sum', '\\hat': '', '\\mid': '|', '\\{': '{', '\\}': '}',
        '\\,': ' ', '\\;': ' ', '\\ ': ' ', '\\quad': '   ', '\\ldots': '...',
        '\\wedge': 'and', '\\emptyset': '{}', '\\ne': '!=',
    }
    for k, v in repl.items():
        s = s.replace(k, v)
    s = s.replace('^2', '^2').replace('_', '_')
    s = re.sub(r'\\[a-zA-Z]+', '', s)   # drop any remaining commands
    s = s.replace('{', '').replace('}', '')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def inline_text(s):
    """Convert inline markdown/LaTeX to plain-ish text (keep bold/italic markers)."""
    s = re.sub(r'\\\((.*?)\\\)', lambda m: latex_to_text(m.group(1)), s)
    return s


# ----------------------------------------------------------------------------
# Markdown parsing into blocks
# ----------------------------------------------------------------------------

def parse_blocks(md):
    lines = md.split('\n')
    blocks = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        if stripped.startswith('```'):
            code = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code.append(lines[i])
                i += 1
            i += 1
            blocks.append(('code', '\n'.join(code)))
            continue
        if stripped == '\\[':
            math = []
            i += 1
            while i < len(lines) and lines[i].strip() != '\\]':
                math.append(lines[i].strip())
                i += 1
            i += 1
            blocks.append(('math', ' '.join(math)))
            continue
        if stripped.startswith('#'):
            m = re.match(r'^(#+)\s+(.*)$', stripped)
            level = len(m.group(1))
            blocks.append(('h%d' % level, inline_text(m.group(2))))
            i += 1
            continue
        if stripped.startswith('|'):
            table = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                row = lines[i].strip()
                if not re.match(r'^\|[\s:|-]+\|$', row):
                    cells = [inline_text(c.strip()) for c in row.strip('|').split('|')]
                    table.append(cells)
                i += 1
            blocks.append(('table', table))
            continue
        if re.match(r'^[-*]\s+', stripped):
            items = []
            while i < len(lines) and re.match(r'^[-*]\s+', lines[i].strip()):
                items.append(inline_text(re.sub(r'^[-*]\s+', '', lines[i].strip())))
                i += 1
            blocks.append(('ul', items))
            continue
        if re.match(r'^\d+\.\s+', stripped):
            items = []
            while i < len(lines) and re.match(r'^\d+\.\s+', lines[i].strip()):
                items.append(inline_text(re.sub(r'^\d+\.\s+', '', lines[i].strip())))
                i += 1
            blocks.append(('ol', items))
            continue
        if stripped == '---':
            blocks.append(('hr', None))
            i += 1
            continue
        para = [inline_text(stripped)]
        i += 1
        while i < len(lines) and lines[i].strip() and not re.match(r'^(#|\||- |\* |\d+\.|```|\\\[|---)', lines[i].strip()):
            para.append(inline_text(lines[i].strip()))
            i += 1
        blocks.append(('p', ' '.join(para)))
    return blocks


# ----------------------------------------------------------------------------
# DOCX generation
# ----------------------------------------------------------------------------

def add_docx_runs(par, text, base_font=None):
    # handle **bold** and `code`
    tokens = re.split(r'(\*\*.*?\*\*|`[^`]*`)', text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith('**') and tok.endswith('**'):
            r = par.add_run(tok[2:-2]); r.bold = True
        elif tok.startswith('`') and tok.endswith('`'):
            r = par.add_run(tok[1:-1]); r.font.name = 'Consolas'
        else:
            par.add_run(tok)


def build_docx(blocks):
    from docx import Document
    from docx.shared import Pt
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(10.5)
    for kind, content in blocks:
        if kind == 'h1':
            doc.add_heading(content, level=1)
        elif kind == 'h2':
            doc.add_heading(content, level=2)
        elif kind == 'h3':
            doc.add_heading(content, level=3)
        elif kind in ('h4', 'h5', 'h6'):
            doc.add_heading(content, level=3)
        elif kind == 'p':
            p = doc.add_paragraph()
            add_docx_runs(p, content)
        elif kind == 'math':
            p = doc.add_paragraph()
            p.alignment = 1  # center
            r = p.add_run(latex_to_text(content))
            r.italic = True
            r.font.name = 'Cambria Math'
        elif kind == 'ul':
            for it in content:
                p = doc.add_paragraph(style='List Bullet')
                add_docx_runs(p, it)
        elif kind == 'ol':
            for it in content:
                p = doc.add_paragraph(style='List Number')
                add_docx_runs(p, it)
        elif kind == 'code':
            for line in content.split('\n'):
                p = doc.add_paragraph()
                r = p.add_run(line)
                r.font.name = 'Consolas'
        elif kind == 'table':
            rows = content
            if not rows:
                continue
            ncols = max(len(r) for r in rows)
            t = doc.add_table(rows=len(rows), cols=ncols)
            t.style = 'Light Grid Accent 1'
            for ri, row in enumerate(rows):
                for ci in range(ncols):
                    cell = t.cell(ri, ci)
                    cell.text = ''
                    par = cell.paragraphs[0]
                    val = row[ci] if ci < len(row) else ''
                    add_docx_runs(par, val)
                    if ri == 0:
                        for run in par.runs:
                            run.bold = True
        elif kind == 'hr':
            doc.add_paragraph('_' * 60)
    doc.save(DOCX)


# ----------------------------------------------------------------------------
# PDF generation
# ----------------------------------------------------------------------------

UNICODE_MAP = {
    '\u2192': '->', '\u2190': '<-', '\u2264': '<=', '\u2265': '>=',
    '\u2229': 'intersection', '\u222a': 'union', '\u2208': ' in ',
    '\u2211': 'sum', '\u2212': '-', '\u00d7': 'x', '\u2260': '!=',
    '\u2205': '{}', '\u2227': 'and', '\u00b1': '+/-', '\u221a': 'sqrt',
    '\u27e8': '<', '\u27e9': '>', '\u2011': '-', '\u00a0': ' ',
    '\u2261': '=', '\u2248': '~', '\u221e': 'inf', '\u2295': '(+)',
    '\u2194': '<->', '\u21d2': '=>', '\u03bb': 'lambda', '\u03c4': 'tau',
    '\u03b1': 'alpha', '\u03b2': 'beta', '\u03b3': 'gamma', '\u03b4': 'delta',
}


def pdf_escape(s):
    for k, v in UNICODE_MAP.items():
        s = s.replace(k, v)
    s = s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return s


def md_to_rl(s):
    """Convert inline markdown to reportlab markup."""
    s = pdf_escape(s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    s = re.sub(r'`([^`]+)`', r'<font face="Courier">\1</font>', s)
    return s


def build_pdf(blocks):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether

    styles = getSampleStyleSheet()
    body = ParagraphStyle('BodyX', parent=styles['BodyText'], fontSize=9.5, leading=13, spaceAfter=5)
    h1 = ParagraphStyle('H1X', parent=styles['Heading1'], fontSize=15, leading=19, spaceBefore=10, spaceAfter=7)
    h2 = ParagraphStyle('H2X', parent=styles['Heading2'], fontSize=12, leading=15, spaceBefore=9, spaceAfter=5)
    h3 = ParagraphStyle('H3X', parent=styles['Heading3'], fontSize=10.5, leading=13, spaceBefore=7, spaceAfter=4)
    math = ParagraphStyle('MathX', parent=body, alignment=1, fontName='Courier', fontSize=8.5, leading=12,
                          spaceBefore=3, spaceAfter=6, textColor=colors.HexColor('#1a1a5e'))
    cell = ParagraphStyle('CellX', parent=body, fontSize=7.6, leading=9.5, spaceAfter=0)
    cellh = ParagraphStyle('CellHX', parent=cell, fontName='Helvetica-Bold')

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont('Helvetica', 7.5)
        canvas.drawString(2 * cm, 1.15 * cm, 'Amendment-Aware Temporal RAG for Indian Constitutional Legal QA')
        canvas.drawRightString(A4[0] - 2 * cm, 1.15 * cm, 'Page %d' % doc.page)
        canvas.restoreState()

    doc = SimpleDocTemplate(PDF, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=1.9 * cm, bottomMargin=1.9 * cm,
                            title='Amendment-Aware Temporal RAG for Indian Constitutional Legal Question Answering',
                            author='Indian Constitution Temporal QA research project')
    story = []
    for kind, content in blocks:
        if kind == 'h1':
            story.append(Paragraph(md_to_rl(content), h1))
        elif kind == 'h2':
            story.append(Paragraph(md_to_rl(content), h2))
        elif kind.startswith('h'):
            story.append(Paragraph(md_to_rl(content), h3))
        elif kind == 'p':
            story.append(Paragraph(md_to_rl(content), body))
        elif kind == 'math':
            story.append(Paragraph(pdf_escape(latex_to_text(content)), math))
        elif kind == 'ul':
            for it in content:
                story.append(Paragraph('&#8226; ' + md_to_rl(it), body))
        elif kind == 'ol':
            for n, it in enumerate(content, 1):
                story.append(Paragraph('%d. ' % n + md_to_rl(it), body))
        elif kind == 'code':
            for line in content.split('\n'):
                story.append(Paragraph('<font face="Courier">%s</font>' % pdf_escape(line),
                                       ParagraphStyle('CodeX', parent=body, fontName='Courier', fontSize=8, leading=10)))
        elif kind == 'table':
            rows = content
            if not rows:
                continue
            ncols = max(len(r) for r in rows)
            data = []
            for ri, row in enumerate(rows):
                r = []
                for ci in range(ncols):
                    val = row[ci] if ci < len(row) else ''
                    r.append(Paragraph(md_to_rl(val), cellh if ri == 0 else cell))
                data.append(r)
            t = Table(data, repeatRows=1)
            t.setStyle(TableStyle([
                ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#888888')),
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e8e8f2')),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('LEFTPADDING', (0, 0), (-1, -1), 3),
                ('RIGHTPADDING', (0, 0), (-1, -1), 3),
                ('TOPPADDING', (0, 0), (-1, -1), 2),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
            ]))
            story.append(Spacer(1, 3))
            story.append(t)
            story.append(Spacer(1, 7))
        elif kind == 'hr':
            story.append(Spacer(1, 4))
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def main():
    md = open(MD, 'r', encoding='utf-8').read()
    blocks = parse_blocks(md)
    print('blocks parsed:', len(blocks))
    build_docx(blocks)
    print('wrote', DOCX)
    build_pdf(blocks)
    print('wrote', PDF)


if __name__ == '__main__':
    main()
