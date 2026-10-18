
from sentence_transformers import SentenceTransformer
from typing import List, Tuple
from src.types.chunking import Chunk, ChunkPair

# ----------------------------------------------------------
# Format chunk content into a string if path value representation
# ----------------------------------------------------------
def format_chunk(chunk: Chunk):
    content = chunk.content
    if isinstance(content, str):
        return content
    return "\n".join(
        f"{path} : {value}"
        for path, value in content
    )

# ----------------------------------------------------------
# Class for similarity matching using text embedding using SentenceTransformers
#
# Default embedding model sentence-transformers/all-MiniLM-L6-v2
# ----------------------------------------------------------
class SimilarityMatcher:

    def __init__(
        self, 
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
    ):
        self.model_name = model_name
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
    ) -> Tuple[List[ChunkPair], List[ChunkPair]]:

        if not chunks1 or not chunks2:
            return [], []

        doc1_id = chunks1[0].document_id
        doc2_id = chunks2[0].document_id

        embeddings1 = self.embed_chunks(chunks1)
        embeddings2 = self.embed_chunks(chunks2)

        similarities = self.model.similarity(embeddings1, embeddings2)



        similar_pairs: List[ChunkPair] = []
        removed_pairs: List[ChunkPair] = []
        total_pairs = 0

        print(f"\nUsing embedding model: {self.model_name}")
        print(f"\nStarting similarity matching between: {doc1_id} <-> {doc2_id}")

        for i, chunk1 in enumerate(chunks1):
            for j, chunk2 in enumerate(chunks2):
                similarity = similarities[i, j]

                print(
                    f"{chunk1.id} <-> {chunk2.id}: "
                    f"similarity={similarity:.3f}, "
                )
                if similarity >= threshold:
                    similar_pairs.append(
                        ChunkPair(left=chunk1, right=chunk2, similarity_score=similarity)
                    )
                else:
                    removed_pairs.append(
                        ChunkPair(left=chunk1, right=chunk2, similarity_score=similarity)
                    )
                total_pairs += 1

        total_pairs = len(similar_pairs) + len(removed_pairs)

        print(f"\nCompleted similarity matching between: {doc1_id} <-> {doc2_id}")
        print(f"Selected {len(similar_pairs)} / {total_pairs} pairs")

        return similar_pairs, removed_pairs
