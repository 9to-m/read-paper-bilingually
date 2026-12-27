"""Pair an original PDF with its page-aligned translation. Requires PyMuPDF."""
import argparse
from pathlib import Path

import pymupdf as pdf


def combine(source, translated, output):
    if output.resolve() in {source.resolve(), translated.resolve()}:
        raise ValueError("Choose an output path distinct from the inputs.")
    with pdf.open(source) as left, pdf.open(translated) as right, pdf.open() as result:
        if not left.page_count or left.page_count != right.page_count:
            raise ValueError("The original and translation must have matching page counts.")
        for document in (left, right):
            document.bake()
        for index in range(left.page_count):
            pages = [left[index], right[index]]
            for page in pages:
                if page.rotation:
                    page.remove_rotation()
            bounds = pages[0].rect
            if any(abs(a - b) > 1 for a, b in zip(bounds, pages[1].rect)):
                raise ValueError(f"Match the translated page dimensions on page {index + 1}.")
            w, h = bounds.width, bounds.height
            spread = result.new_page(width=2 * w, height=h)
            for side, page in enumerate(pages):
                if page.get_contents():
                    spread.show_pdf_page(pdf.Rect(side*w, 0, (side+1)*w, h), page.parent, index)
            spread.draw_line((w, 0), (w, h), color=(0.87,)*3, width=0.45)
        result.set_metadata({"title": left.metadata.get("title") or source.stem,
                             "author": left.metadata.get("author") or ""})
        if left.get_toc():
            result.set_toc(left.get_toc())
        result.save(output, garbage=4, deflate=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("source", "translated", "output"):
        parser.add_argument(arg, type=Path)
    args = parser.parse_args()
    combine(args.source, args.translated, args.output)
