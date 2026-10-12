
from typing import Tuple
from src.types.chunking import ChunkPairDict, ChunkDict
from src.types.experiment_config import ChunkingMethod
from src.candidate_pairing import SimilarityMatcher
from itertools import combinations

def select_candidate_pairs(
        chunks: ChunkDict, 
        similarity_threshold: float, 
        chunking_strategy: ChunkingMethod
        ) -> Tuple[ChunkPairDict, ChunkPairDict]:

    selected_pairs: ChunkPairDict = {}
    removed_pairs: ChunkPairDict = {}

    matcher = SimilarityMatcher()

    document_ids = chunks.keys()

    for doc1, doc2 in combinations(document_ids, 2):

        selected, removed = matcher.select_similar_chunks(chunks[doc1], chunks[doc2], similarity_threshold)

        key = (doc1, doc2)

        selected_pairs[key] = selected
        removed_pairs[key] = removed

    return selected_pairs, removed_pairs