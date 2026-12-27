
import re


class CitationService:

    @staticmethod
    def build_sources(chunks: list[dict]) -> list[dict]:
        sources = []

        for index, chunk in enumerate(chunks, start=1):
            sources.append({
                "source_id": f"S{index}",
                "document_id": str(chunk["document_id"]),
                "chunk_id": chunk["chunk_id"],
                "filename": chunk["filename"],
                "page_number": chunk["page_number"],
                "content": chunk["content"],
            })

        return sources

    @staticmethod
    def extract_used_sources(
        answer: str,
        sources: list[dict],
    ) -> list[dict]:

        used_ids = set(
            re.findall(r"\[S(\d+)\]", answer)
        )

        return [
            {
                "document_id": source["document_id"],
                "chunk_id": source["chunk_id"],
                "filename": source["filename"],
                "page_number": source["page_number"],
                "relevant_text": source["content"],
            }
            for source in sources
            if source["source_id"][1:] in used_ids
        ]
