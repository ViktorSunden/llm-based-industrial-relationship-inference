
from src.types.evaluation import CandidateRemovalResult
from src.types.chunking import ChunkPair
from src.knowledge_graph.querying import get_removed_relationship_matches
from rdflib import Graph
from typing import List

def evaluate_candidate_filtering(graph: Graph) -> CandidateRemovalResult:
    print("\nStarting evaluation of removed relationships...")
    print("Running evaluation graph queries...")
    rows = list(get_removed_relationship_matches(graph))
    print(f"Finished queries!")

    print("\nCalculating results...")
    removed_relationships = {
        row.gtRelationship
        for row in rows
    }
    print(
        "\nFinished evaluation of removed relationships:"
        f"\nRemoved Ground Truth Relationships During Candidate Filtering: {len(removed_relationships)}"
    )

    return CandidateRemovalResult(
        evaluation_graph=graph,
        removed_relationships=len(removed_relationships),
    )

