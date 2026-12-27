import pymupdf
from pathlib import Path


class PDFExtractionError(Exception):
    pass


class PDFExtractionService:

    @staticmethod
    def extract_pages(file_path: str) -> list[dict]:
        path = Path(file_path)

        if not path.exists():
            raise PDFExtractionError("PDF file not found.")

        pages = []

        try:
            with pymupdf.open(path) as pdf:

                if pdf.is_encrypted:
                    raise PDFExtractionError(
                        "Encrypted PDFs are not supported."
                    )

                if pdf.page_count == 0:
                    raise PDFExtractionError(
                        "PDF contains no pages."
                    )

                for page_index in range(pdf.page_count):
                    page = pdf.load_page(page_index)

                    blocks = page.get_text("blocks", sort=True)

                    block_texts = []

                    for block in blocks:
                        # Text blocks have text at index 4.
                        # Ignore image-only and non-text blocks.
                        if len(block) < 5:
                            continue

                        text = block[4].strip()

                        if text:
                            block_texts.append(text)

                    page_text = "\n\n".join(block_texts).strip()

                    pages.append({
                        "page_number": page_index + 1,
                        "text": page_text,
                        "char_count": len(page_text),
                        "is_empty": not bool(page_text),
                    })

            if not any(page["text"] for page in pages):
                raise PDFExtractionError(
                    "No extractable text found. This PDF may be scanned."
                )

            return pages

        except PDFExtractionError:
            raise

        except Exception as exc:
            raise PDFExtractionError(
                f"Could not extract PDF text: {exc}"
            ) from exc