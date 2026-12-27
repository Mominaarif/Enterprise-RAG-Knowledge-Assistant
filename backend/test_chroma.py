import asyncio

from app.services.retrieval_service import RetrievalService


async def main():

    service = RetrievalService()

    results = await service.retrieve(
        question="What is the applicant's application status?",
        organization_id="6b2d3ad99ba37522aa10ef88",
        workspace_id="6b2d4d169ba37522aa10ef8b",
        document_ids=[
            "6b2fa24ad7a204e016d77dc0"
        ],
        top_k=2,
    )

    print("Retrieved chunks:", len(results))

    for item in results:
        print("\nVector ID:", item["vector_id"])
        print("Similarity:", item["similarity"])
        print("Page:", item["metadata"]["page_number"])
        print("Filename:", item["metadata"]["filename"])
        print("Content:", item["content"])


if __name__ == "__main__":
    asyncio.run(main())
