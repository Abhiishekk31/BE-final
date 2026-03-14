"""
ChromaDB Vector Store Indexer
==============================
Reads guideline documents from the /documents folder, chunks them,
embeds with sentence-transformers, and persists to ChromaDB.
"""

import os
import glob
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

DOCUMENTS_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "documents")
CHROMA_DB_DIR = os.path.join(os.path.dirname(__file__), "chroma_db")
EMBEDDING_MODEL = "all-MiniLM-L6-v2"


def load_documents(docs_dir: str = DOCUMENTS_DIR) -> list[dict]:
    """Load all .txt files from the documents directory."""
    documents = []
    for filepath in sorted(glob.glob(os.path.join(docs_dir, "*.txt"))):
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()
        filename = os.path.basename(filepath)
        documents.append({
            "content": content,
            "metadata": {
                "source": filename,
                "type": "guideline",
            },
        })
        print(f"  📄 Loaded: {filename} ({len(content)} chars)")
    return documents


def chunk_documents(documents: list[dict], chunk_size: int = 500, chunk_overlap: int = 50) -> tuple[list[str], list[dict]]:
    """Split documents into overlapping chunks."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    texts = []
    metadatas = []
    for doc in documents:
        chunks = splitter.split_text(doc["content"])
        for i, chunk in enumerate(chunks):
            texts.append(chunk)
            metadatas.append({
                **doc["metadata"],
                "chunk_index": i,
            })
    return texts, metadatas


def build_vector_store(
    docs_dir: str = DOCUMENTS_DIR,
    persist_dir: str = CHROMA_DB_DIR,
) -> Chroma:
    """Full indexing pipeline: load → chunk → embed → persist."""
    print("=" * 60)
    print("  CLINICAL DSS — RAG Indexing Pipeline")
    print("=" * 60)

    # 1. Load
    print("\n📂 Loading documents...")
    documents = load_documents(docs_dir)
    if not documents:
        raise FileNotFoundError(f"No .txt files found in {docs_dir}")

    # 2. Chunk
    print(f"\n🔪 Chunking {len(documents)} documents...")
    texts, metadatas = chunk_documents(documents)
    print(f"   Created {len(texts)} chunks")

    # 3. Embed & persist
    print(f"\n🧠 Embedding with {EMBEDDING_MODEL}...")
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)

    # Remove old DB if exists
    if os.path.exists(persist_dir):
        import shutil
        shutil.rmtree(persist_dir)

    vectorstore = Chroma.from_texts(
        texts=texts,
        metadatas=metadatas,
        embedding=embeddings,
        persist_directory=persist_dir,
        collection_name="icmr_csi_guidelines",
    )

    print(f"\n✅ Vector store built and persisted to {persist_dir}")
    print(f"   Collection: icmr_csi_guidelines ({len(texts)} vectors)")
    return vectorstore


def get_vector_store(persist_dir: str = CHROMA_DB_DIR) -> Chroma:
    """Load an existing vector store."""
    embeddings = HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)
    return Chroma(
        persist_directory=persist_dir,
        embedding_function=embeddings,
        collection_name="icmr_csi_guidelines",
    )


if __name__ == "__main__":
    build_vector_store()
