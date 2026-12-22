
from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import os
import json
import re

model = SentenceTransformer("all-MiniLM-L6-v2")

STORAGE_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "storage"
)

os.makedirs(STORAGE_DIR, exist_ok=True)


class Embeddings:

    def __init__(self):
        self.index = None
        self.chunks = []

    def get_paths(self, document_id):
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", document_id):
            raise ValueError("Invalid document ID")

        return (
            os.path.join(STORAGE_DIR, f"{document_id}.faiss"),
            os.path.join(STORAGE_DIR, f"{document_id}.json")
        )

    def extract_text(self, chunks):
        if not chunks:
            raise ValueError("Chunks cannot be empty")

        self.chunks = chunks

        vectors = model.encode(
            chunks,
            normalize_embeddings=True,
            convert_to_numpy=True
        )

        vectors = np.asarray(vectors, dtype="float32")

        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def save_index(self, document_id):
        if self.index is None:
            raise ValueError("FAISS index is not initialized")

        index_path, metadata_path = self.get_paths(document_id)

        faiss.write_index(self.index, index_path)

        with open(metadata_path, "w", encoding="utf-8") as file:
            json.dump(self.chunks, file, ensure_ascii=False)

    def load_index(self, document_id):
        index_path, metadata_path = self.get_paths(document_id)

        if not os.path.exists(index_path):
            raise FileNotFoundError("Document index not found")

        if not os.path.exists(metadata_path):
            raise FileNotFoundError("Document metadata not found")

        index = faiss.read_index(index_path)

        with open(metadata_path, "r", encoding="utf-8") as file:
            chunks = json.load(file)

        if index.ntotal != len(chunks):
            raise ValueError("Index and chunk data do not match")

        self.index = index
        self.chunks = chunks

    def user_question(self, question):
        vectors = model.encode(
            [question],
            normalize_embeddings=True,
            convert_to_numpy=True
        )

        return np.asarray(vectors, dtype="float32")

    def Search_engine(self, question, k=2):
        if self.index is None:
            raise ValueError("Load a document before searching")

        if k < 1:
            raise ValueError("k must be at least 1")

        if not self.chunks:
            return []

        question_vector = self.user_question(question)
        actual_k = min(k, self.index.ntotal)

        scores, indices = self.index.search(
            question_vector,
            actual_k
        )

        results = []

        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue

            results.append({
                "chunk": self.chunks[int(idx)],
                "score": float(score)
            })

        return results
