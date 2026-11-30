"""Reproduce page text, PNGs and contact sheets from the four archived PDFs."""
from pathlib import Path
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    'P05': 'systems-14-00167-v2.pdf',
    'P06': 'remotesensing-12-03112.pdf',
    'P07': 'DASC 2024  UAS AAM Human Factors.pdf',
    'P08': '1-s2.0-S2352146521008838-main.pdf',
}

for source_id, filename in FILES.items():
    with pymupdf.open(ROOT / '01_sources/papers' / filename) as document:
        target = ROOT / '02_extractions'
        target.mkdir(exist_ok=True)
        (target / f'{source_id}.txt').write_text(
            '\n\n'.join(f'=== PDF PAGE {i + 1} ===\n' + page.get_text()
                         for i, page in enumerate(document)), encoding='utf-8')
        page_dir = target / f'{source_id}_pages'
        page_dir.mkdir(exist_ok=True)
        for index, page in enumerate(document):
            page.get_pixmap().save(page_dir / f'page_{index + 1:03d}.png')
        for start in range(0, len(document), 12):
            with pymupdf.open() as sheet:
                page = sheet.new_page(width=1200, height=1200)
                for slot, index in enumerate(range(start, min(start + 12, len(document)))):
                    x, y = (slot % 4) * 300, (slot // 4) * 400
                    page.insert_text((x + 8, y + 13),
                                     f'{source_id} PDF page {index + 1}', fontsize=11)
                    page.show_pdf_page(pymupdf.Rect(x + 4, y + 18, x + 296, y + 395),
                                       document, index)
                page.get_pixmap().save(target / f'{source_id}_contact_{start // 12 + 1}.png')
