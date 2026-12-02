
import os
import numpy as np
import faiss

from sentence_transformers import SentenceTransformer


class CynbitRAG:

    def __init__(self, file_path):

        self.file_path = file_path

        self.model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        self.documents = []
        self.index = None

        self.load_documents()
        self.create_embeddings()

    def load_documents(self):

        if not os.path.exists(self.file_path):
            raise FileNotFoundError(self.file_path)

        with open(
            self.file_path,
            "r",
            encoding="utf-8"
        ) as file:

            text = file.read()

        chunk_size = 500
        overlap = 100

        start = 0

        while start < len(text):

            end = start + chunk_size

            chunk = text[start:end].strip()

            if chunk:
                self.documents.append(chunk)

            start += chunk_size - overlap

    def create_embeddings(self):

        embeddings = self.model.encode(
            self.documents,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        embeddings = np.asarray(
            embeddings,
            dtype="float32"
        )

        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatIP(dimension)

        self.index.add(embeddings)

    def retrieve(self, query, top_k=3):

        query_embedding = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        query_embedding = np.asarray(
            query_embedding,
            dtype="float32"
        )

        scores, indices = self.index.search(
            query_embedding,
            min(top_k, len(self.documents))
        )

        results = []

        for score, idx in zip(scores[0], indices[0]):

            if idx == -1:
                continue

            results.append({
                "content": self.documents[idx],
                "score": float(score)
            })

        return results

    def get_context(self, query):

        results = self.retrieve(query)

        relevant_results = [
            item for item in results
            if item["score"] >= 0.30
        ]

        if not relevant_results:
            return ""

        return "\n\n".join(
            item["content"]
            for item in relevant_results
        )
