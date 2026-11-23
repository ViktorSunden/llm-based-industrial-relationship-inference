
from src.types.evaluation import CandidateRemovalResult
from src.knowledge_graph.querying import get_removed_relationship_matches
from rdflib import Graph

# ----------------------------------------------------------
# Candidate Filtering Evaluation
#
# Evaluates the candidate filtering stage by identifying
# ground-truth relationships associated with candidate pairs
# that were removed during filtering.
#
# Uses knowledge graph queries to determine how many
# ground-truth relationships were affected by candidate
# filtering and summarizes the evaluation results.
# ----------------------------------------------------------


def removed_relationships_json(rows):

    comparisons = []

    for row in rows:

        comparisons.append({
            "removed_relationship": {
                "relationship": row.gtRelationship,
                "subject": row.gtSubject,
                "object": row.gtObject,
                "source_subject": row.gtSourceSubject,
                "source_object": row.gtSourceObject,
            }
        })

    return comparisons


def evaluate_candidate_filtering(graph: Graph, total_pairs: int, removed_pairs: int) -> CandidateRemovalResult:
    print("\nStarting evaluation of removed relationships...")
    print("Running evaluation graph queries...")
    rows = list(get_removed_relationship_matches(graph))
    print(f"Finished queries!")

    removed_relationships_query = removed_relationships_json(rows)

    print("\nCalculating results...")
    removed_relationships = {
        (row.gtSourceSubject,
        row.gtSourceObject)
        for row in rows
    }
    print(
        "\nFinished evaluation of removed relationships:"
        f"\nRemoved Chunk Pairs: {removed_pairs} / {total_pairs}"
        f"\nRemoved Ground Truth Relationships During Candidate Filtering: {len(removed_relationships)}"
    )

    return CandidateRemovalResult(
        evaluation_graph=graph,
        removed_relationships_query_result=removed_relationships_query,
        removed_relationships=len(removed_relationships),
        total_pairs=total_pairs,
        removed_pairs=removed_pairs
    )

