
from sentence_transformers import SentenceTransformer
from typing import List
from src.types.chunking import Chunk, ChunkPair
from src.types.preprocessing import FlatItemList


def format_chunk(chunk: Chunk):
    content = chunk.content
    if isinstance(content, str):
        return content
    return "\n".join(
        f"{path} : {value}"
        for path, value in content
    )


class SimilarityMatcher:

    def __init__(
        self, 
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        ground_truth: FlatItemList = None
    ):
            
        self.model = SentenceTransformer(model_name)

    def embed_chunks(self, chunks: List[Chunk]) -> List[List[float]]:

        texts = []
        for c in chunks:
            if isinstance(c.content, str):
                text = c.content
            else:
                text = format_chunk(c)
                
            texts.append(text)

        embeddings = self.model.encode(texts)
            
        return embeddings

    def select_similar_chunks(
        self,
        chunks1: List[Chunk],
        chunks2: List[Chunk],
        threshold: float = 0.8
    ) -> List[ChunkPair]:

        embeddings1 = self.embed_chunks(chunks1)
        embeddings2 = self.embed_chunks(chunks2)

        similarities = self.model.similarity(embeddings1, embeddings2)

        similar_pairs = []
        removed_pairs = []

        for i, chunk1 in enumerate(chunks1):
            for j, chunk2 in enumerate(chunks2):
                similarity = similarities[i, j]
                print(f"Similarity between chunk {i} and chunk {j}: {similarity:.4f}")
                if similarity >= threshold:
                    similar_pairs.append(
                        ChunkPair(left=chunk1, right=chunk2)
                    )
                else:
                    removed_pairs.append(
                        ChunkPair(left=chunk1, right=chunk2)
                    )

        removed_relationships = self.count_removed_relationships(removed_pairs)

        return similar_pairs, removed_relationships

    def count_removed_relationships(
        self,
        removed_pairs: List[ChunkPair]
    ) -> int:

        removed_relationships = 0

        return removed_relationships