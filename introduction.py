"""Display the Introduction from the supplied edition without changing its layout."""
from io import BytesIO
from pathlib import Path

import fitz

from source import InputError


INTRODUCTION_PATH = Path(__file__).resolve().parent / 'introduction.pdf'
INTRODUCTION_PAGES = 9


def render_introduction(page_number=0):
    with fitz.open(INTRODUCTION_PATH) as document:
        total = len(document)
        if not isinstance(page_number, int) or not 0 <= page_number < total:
            raise InputError(f'Choose an Introduction page from 1 to {total}.')
        image = document[page_number].get_pixmap(matrix=fitz.Matrix(1.8, 1.8))
        return BytesIO(image.tobytes('png')), total
