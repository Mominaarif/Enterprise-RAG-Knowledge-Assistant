
import fitz


def extract_pdf_pages(file_path: str):

    pages = []

    pdf = fitz.open(file_path)

    try:
        for page_index, page in enumerate(pdf):

            text = page.get_text("text")

            if not text.strip():
                continue

            pages.append({
                "page_number": page_index + 1,
                "content": text.strip()
            })

    finally:
        pdf.close()

    if not pages:
        raise ValueError(
            "No extractable text found in this PDF. "
            "It may be scanned or image-based."
        )

    return pages
