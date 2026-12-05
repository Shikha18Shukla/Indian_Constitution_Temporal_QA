#!/usr/bin/env python
"""Verify that the final Markdown, DOCX and PDF agree on key content."""
import os, re

BASE = r'C:\Users\shikh\Desktop\Indian_Constitution_Temporal_QA\results\final_submission\final_integrated_release'
MD = os.path.join(BASE, 'Temporal_RAG_Research_Paper_Final.md')
DOCX = os.path.join(BASE, 'Temporal_RAG_Research_Paper_Final.docx')
PDF = os.path.join(BASE, 'Temporal_RAG_Research_Paper_Final.pdf')

md = open(MD, encoding='utf-8').read()

# DOCX text
from docx import Document
doc = Document(DOCX)
docx_parts = []
for p in doc.paragraphs:
    if p.text.strip():
        docx_parts.append(p.text)
for t in doc.tables:
    for row in t.rows:
        for cell in row.cells:
            if cell.text.strip():
                docx_parts.append(cell.text)
docx_text = '\n'.join(docx_parts)

# PDF text
from pypdf import PdfReader
reader = PdfReader(PDF)
pdf_pages = len(reader.pages)
pdf_text = '\n'.join((pg.extract_text() or '') for pg in reader.pages)

def norm(s):
    s = s.replace('\u2014', '-').replace('\u2013', '-').replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    return re.sub(r'\s+', ' ', s).lower()

nd, ndocx, npdf = norm(md), norm(docx_text), norm(pdf_text)

probes = [
    'amendment-aware temporal retrieval-augmented generation',
    'abstract',
    'wrong-version retrieval',
    'incorrect effective date',
    'citation failure',
    'citation requirement follows',
    'c-baseline',
    'c-structured',
    'c-full',
    'e17',
    'fix 1',
    'not constitution-wide',
    'wilson',
    'references',
    'q033-q042',
    'q033-q042',
]

print('PDF pages:', pdf_pages)
print('DOCX chars:', len(docx_text), '| PDF chars:', len(pdf_text), '| MD chars:', len(md))
print()
print('Probe | in MD | in DOCX | in PDF')
for p in probes:
    q = norm(p)
    print('%-52s %-6s %-7s %s' % (p[:50], q in nd, q in ndocx, q in npdf))

# Key numeric values must appear in all three
numbers = ['8/10', '7/10', '6/10', '0/7', '10/10', '23/23', '4/6', '2/10', '3/10', '4/10', '7/7']
print()
print('Number | in MD | in DOCX | in PDF')
for n in numbers:
    print('%-8s %-6s %-7s %s' % (n, n in md, n in docx_text, n in pdf_text))

# Section headings present?
heads = ['Abstract', 'Introduction', 'Related Work', 'Methodology', 'Experimental Setup',
         'Results', 'Table I', 'Table II', 'Supplementary Diagnostic Results',
         'Detailed Discussion', 'Failure Analysis', 'Limitations and Threats to Validity',
         'Reproducibility and Implementation Details', 'Conclusion', 'References']
print()
missing_docx = [h for h in heads if norm(h) not in ndocx]
missing_pdf = [h for h in heads if norm(h) not in npdf]
print('Headings missing from DOCX:', missing_docx or 'none')
print('Headings missing from PDF:', missing_pdf or 'none')

# Tables present in docx?
print('Tables in DOCX:', len(doc.tables))
