import asyncio
import re

from collections import defaultdict

from langchain_chroma import Chroma

from langchain_community.retrievers import BM25Retriever

from rag_system.models import embeddings

from rag_system.ingestion import (
    DB_PATH,
    COLLECTION_NAME,
    load_documents,
    split_documents
)


def tokenize(text: str):

    return re.findall(r"\w+", text.lower())


class HybridRetriever:

    def __init__(self):

        self.vector_store = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=str(DB_PATH)
        )

        self.semantic_retriever = (
            self.vector_store.as_retriever(
                search_type="similarity",
                search_kwargs={"k": 6}
            )
        )

        documents = load_documents()

        chunks = split_documents(documents)

        self.bm25_retriever = BM25Retriever.from_documents(
            chunks,
            preprocess_func=tokenize
        )

        self.bm25_retriever.k = 6

        self.semantic_weight = 0.6

        self.bm25_weight = 0.4

        self.rrf_constant = 60

        self.final_k = 4


    def reciprocal_rank_fusion(
        self,
        semantic_docs,
        bm25_docs
    ):

        scores = defaultdict(float)

        documents = {}

        ranked_results = [
            (semantic_docs, self.semantic_weight),
            (bm25_docs, self.bm25_weight)
        ]

        for results, weight in ranked_results:

            for rank, doc in enumerate(
                results,
                start=1
            ):

                chunk_id = doc.metadata["chunk_id"]

                scores[chunk_id] += (
                    weight /
                    (self.rrf_constant + rank)
                )

                documents[chunk_id] = doc

        ranked_ids = sorted(
            scores,
            key=scores.get,
            reverse=True
        )

        return [
            documents[chunk_id]
            for chunk_id in ranked_ids[:self.final_k]
        ]


    async def retrieve(self, query: str):

        semantic_docs, bm25_docs = await asyncio.gather(
            self.semantic_retriever.ainvoke(query),
            self.bm25_retriever.ainvoke(query)
        )

        final_documents = self.reciprocal_rank_fusion(
            semantic_docs,
            bm25_docs
        )

        return final_documents


hybrid_retriever = HybridRetriever()