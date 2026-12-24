
from langchain_text_splitters import RecursiveCharacterTextSplitter


def create_chunks(pages):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ],
        add_start_index=True
    )

    chunks = []

    for page in pages:

        documents = splitter.create_documents(
            texts=[page["content"]],
            metadatas=[{
                "page_number": page["page_number"]
            }]
        )

        for document in documents:

            chunks.append({
                "content": document.page_content,
                "page_number": document.metadata[
                    "page_number"
                ],
                "start_index": document.metadata.get(
                    "start_index", 0
                )
            })

    return chunks
