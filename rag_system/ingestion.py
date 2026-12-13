from pathlib import Path
from collections import defaultdict

from langchain_community.document_loaders import (
    DirectoryLoader,
    TextLoader
)

from langchain_text_splitters import (
    RecursiveCharacterTextSplitter
)

from langchain_chroma import Chroma

from rag_system.models import embeddings


BASE_DIR = Path(__file__).resolve().parent

DOCUMENT_PATH = BASE_DIR / "knowledge_base"

DB_PATH = BASE_DIR / "chroma_db"

COLLECTION_NAME = "iot_cybersecurity"


def load_documents():

    loader = DirectoryLoader(
        str(DOCUMENT_PATH),
        glob="**/*.md",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )

    documents = loader.load()

    if not documents:
        raise ValueError("No knowledge base documents found")

    return documents


def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=130,
        add_start_index=True
    )

    chunks = splitter.split_documents(documents)

    chunk_counts = defaultdict(int)

    for chunk in chunks:

        source = Path(chunk.metadata["source"])

        document_id = source.stem

        chunk_counts[document_id] += 1

        chunk.metadata = {
            "source": source.name,
            "document_id": document_id,
            "chunk_id": (
                f"{document_id}_"
                f"{chunk_counts[document_id]:03d}"
            ),
            "start_index": chunk.metadata["start_index"]
        }

    return chunks


def ingest_documents():

    documents = load_documents()

    print(f"Documents loaded: {len(documents)}")

    chunks = split_documents(documents)

    print(f"Chunks generated: {len(chunks)}")

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(DB_PATH)
    )

    existing_ids = vector_store.get()["ids"]

    if existing_ids:

        vector_store.delete(ids=existing_ids)

    vector_store.add_documents(
        documents=chunks,
        ids=[
            chunk.metadata["chunk_id"]
            for chunk in chunks
        ]
    )

    print("Documents stored successfully")

    print(f"Vector store location: {DB_PATH}")


if __name__ == "__main__":

    ingest_documents()