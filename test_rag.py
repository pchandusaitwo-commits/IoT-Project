import asyncio
import time

from rag_system.retriever import hybrid_retriever


async def main():

    while True:

        query = input("\nEnter query: ").strip()

        if query.lower() in ["exit", "stop"]:
            break

        if not query:
            continue

        start = time.perf_counter()

        documents = await hybrid_retriever.retrieve(
            query
        )

        elapsed = time.perf_counter() - start

        print(f"\nRetrieval time: {elapsed:.2f}s")

        for i, doc in enumerate(documents, start=1):

            print(f"\nDocument {i}")

            print("Source:", doc.metadata["source"])

            print("Chunk ID:", doc.metadata["chunk_id"])

            print("Content:", doc.page_content)

            print("-" * 60)


asyncio.run(main())