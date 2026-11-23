
from rdflib import Graph

from src.evaluation.inference_evaluation import evaluate_inference
from src.evaluation.candidate_evaluation import evaluate_candidate_filtering
from src.types.evaluation import InferenceResult, CandidateRemovalResult

from typing import Tuple

# ------------------------------------------------------------
# Main evaluation function that evaluates the inference and candidate filtering results
# ------------------------------------------------------------
def evaluation(
        relationship_kg: Graph, 
        ground_truth_kg: Graph, 
        predicate_graph: Graph, 
        removed_relationships_graph: Graph,
        total_pairs: int,
        removed_pairs: int,
        removed_invalid_triples: int
    ) -> Tuple[InferenceResult, CandidateRemovalResult]:

    print("\nStarting evaluation process...")

    inference_evaluation_graph: Graph = relationship_kg + ground_truth_kg + predicate_graph

    inference_results: InferenceResult = evaluate_inference(inference_evaluation_graph, removed_invalid_triples)

    candidate_evaluation_graph: Graph = removed_relationships_graph + ground_truth_kg

    candidate_removal_results: CandidateRemovalResult = evaluate_candidate_filtering(candidate_evaluation_graph, total_pairs, removed_pairs)

    print("\nFinished evaluation!")

    return inference_results, candidate_removal_results
    