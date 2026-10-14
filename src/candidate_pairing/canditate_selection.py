
from typing import Tuple
from src.types.chunking import ChunkPairDict, ChunkDict, ChunkPair
from src.candidate_pairing import SimilarityMatcher
from itertools import combinations

def select_candidate_pairs(
        chunks: ChunkDict, 
        similarity_threshold: float, 
        similarity_matching: bool = True
        ) -> Tuple[ChunkPairDict, ChunkPairDict]:

    selected_pairs: ChunkPairDict = {}
    removed_pairs: ChunkPairDict = {}

    matcher = SimilarityMatcher()

    document_ids = chunks.keys()

    for doc1, doc2 in combinations(document_ids, 2):

        key = (doc1, doc2)

        if similarity_matching is False:

            selected_pairs[key] = [
                (ChunkPair(left=chunk1, right=chunk2))
                for chunk1 in chunks[doc1]
                for chunk2 in chunks[doc2]
            ]
            removed_pairs[key] = []
            continue

        selected, removed = matcher.select_similar_chunks(chunks[doc1], chunks[doc2], similarity_threshold)

        selected_pairs[key] = selected
        removed_pairs[key] = removed

    return selected_pairs, removed_pairs