import re

from app.core.config import settings


class ChunkingService:

    @staticmethod
    def clean_text(text: str) -> str:
        text = text.replace("\x00", " ")
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r"\n{3,}", "\n\n", text)
        return text.strip()

    def split_page(
        self,
        text: str,
        chunk_size: int,
        overlap: int
    ) -> list[dict]:

        if chunk_size <= 0:
            raise ValueError("CHUNK_SIZE must be greater than zero.")

        if overlap < 0 or overlap >= chunk_size:
            raise ValueError(
                "CHUNK_OVERLAP must be non-negative and smaller "
                "than CHUNK_SIZE."
            )

        chunks = []
        start = 0
        text_length = len(text)

        while start < text_length:

            end = min(start + chunk_size, text_length)

            if end < text_length:
                # Prefer ending at a paragraph boundary.
                paragraph_boundary = text.rfind(
                    "\n\n", start, end
                )

                # Otherwise prefer a word boundary.
                word_boundary = text.rfind(" ", start, end)

                boundary = (
                    paragraph_boundary
                    if paragraph_boundary > start + chunk_size // 2
                    else word_boundary
                )

                if boundary > start:
                    end = boundary

            content = text[start:end].strip()

            if content:
                # Find actual trimmed offsets.
                leading_spaces = len(text[start:end]) - len(
                    text[start:end].lstrip()
                )

                actual_start = start + leading_spaces
                actual_end = actual_start + len(content)

                chunks.append({
                    "content": content,
                    "char_start": actual_start,
                    "char_end": actual_end,
                })

            if end >= text_length:
                break

            next_start = max(0, end - overlap)

            if next_start <= start:
                next_start = end

            start = next_start

        return chunks

    def create_chunks(
        self,
        pages: list[dict],
        document_id: str,
        organization_id: str,
        workspace_id: str,
        filename: str
    ) -> list[dict]:

        result = []
        chunk_index = 0

        for page in pages:

            page_number = page["page_number"]
            page_text = self.clean_text(page["text"])

            if not page_text:
                continue

            page_chunks = self.split_page(
                text=page_text,
                chunk_size=settings.CHUNK_SIZE,
                overlap=settings.CHUNK_OVERLAP
            )

            for item in page_chunks:

                result.append({
                    "chunk_id": f"{document_id}:{chunk_index}",
                    "document_id": document_id,
                    "organization_id": organization_id,
                    "workspace_id": workspace_id,
                    "filename": filename,
                    "chunk_index": chunk_index,
                    "page_number": page_number,
                    "page_start": page_number,
                    "page_end": page_number,
                    "char_start": item["char_start"],
                    "char_end": item["char_end"],
                    "content": item["content"],
                    "char_count": len(item["content"]),
                })

                chunk_index += 1

        return result