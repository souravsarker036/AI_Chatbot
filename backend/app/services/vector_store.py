import chromadb


class VectorStore:
    """ChromaDB er upor chhoto wrapper. Baki code ChromaDB er details jane na."""

    def __init__(self, path: str, name: str = "company_docs"):
        self.client = chromadb.PersistentClient(path=path)
        self.collection = self.client.get_or_create_collection(name=name)

    def add_chunks(self, chunks: list[dict]) -> None:
        """chunk = {"id", "text", "embedding", "metadata"}"""
        if not chunks:
            return
        self.collection.add(
            ids=[c["id"] for c in chunks],
            documents=[c["text"] for c in chunks],
            embeddings=[c["embedding"] for c in chunks],
            metadatas=[c["metadata"] for c in chunks],
        )

    def search(self, embedding: list[float], top_k: int = 4) -> list[dict]:
        """Shobcheye kachher top_k chunk dey. distance joto kom, toto kachher."""
        count = self.collection.count()
        if count == 0:
            return []
        res = self.collection.query(
            query_embeddings=[embedding], n_results=min(top_k, count)
        )
        results = []
        for i, chunk_id in enumerate(res["ids"][0]):
            results.append(
                {
                    "id": chunk_id,
                    "text": res["documents"][0][i],
                    "metadata": res["metadatas"][0][i],
                    "distance": res["distances"][0][i],
                }
            )
        return results

    def all_chunks(self) -> list[dict]:
        """Shob chunk dey (keyword search er jonno)."""
        res = self.collection.get()
        return [
            {"id": chunk_id, "text": text, "metadata": meta}
            for chunk_id, text, meta in zip(
                res["ids"], res["documents"], res["metadatas"]
            )
        ]

    def delete_document(self, document_id: int) -> None:
        """Ekta document er shob chunk muche dey (delete ba replace er jonno)."""
        self.collection.delete(where={"document_id": document_id})