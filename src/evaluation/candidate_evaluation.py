
from src.types.chunking import ChunkPair
from src.types.relationship import Relationship
from src.types.experiment_config import ChunkingMethod
from typing import List
from rdflib import Graph

def evaluate_candidate_filtering(removed_pairs: List[ChunkPair], ground_truth: Graph, chunking_strategy: ChunkingMethod) -> List[Relationship]:

    removed_relationships: List[Relationship] = []

    removed_entity_pairs = {}

    if chunking_strategy == ChunkingMethod.ENTITY:

        for pair in removed_pairs:
            pair.left.entity_ids
            pair.right.entity_ids

    else:
        for pair in removed_pairs:
            removed_entity_pairs

