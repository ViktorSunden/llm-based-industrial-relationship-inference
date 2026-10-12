
from src.types.evaluation import CandidateRemovalResult
from src.knowledge_graph.querying import get_removed_relationship_matches
from rdflib import Graph
from typing import List

def evaluate_candidate_filtering(graph: Graph) -> CandidateRemovalResult:

    rows = list(get_removed_relationship_matches(graph))

    removed_relationships = {
        row.gtRelationship
        for row in rows
    }

    return CandidateRemovalResult(
        result_removed_relationship_query=rows,
        removed_relationships=len(removed_relationships),
    )

