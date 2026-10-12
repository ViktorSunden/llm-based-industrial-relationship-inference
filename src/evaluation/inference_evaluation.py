
from rdflib import Graph
from src.knowledge_graph import get_ground_truth_matches, get_inferrence_matches
from src.types.evaluation import InferenceResult

from typing import List

def provenance_key(row, prefix: str) -> tuple:
    return (
        getattr(row, f"{prefix}SourceSubject"),
        getattr(row, f"{prefix}Predicate"),
        getattr(row, f"{prefix}SourceObject"),
        getattr(row, f"{prefix}SubjectDocument"),
        getattr(row, f"{prefix}ObjectDocument")
    )


def evaluate_inference(graph: Graph) -> InferenceResult:

    tp_fn_rows = list(get_ground_truth_matches(graph))

    fp_rows = list(get_inferrence_matches(graph))

    all_gt = {
        provenance_key(row, "gt")
        for row in tp_fn_rows
    }
    

    true_matches = {
        provenance_key(row, "gt")
        for row in tp_fn_rows
        if row.inferredSourceSubject is not None
    }

    all_inferred = {
        provenance_key(row, "inferred")
        for row in fp_rows
    }
    
    matched_inferred = {
        provenance_key(row, "inferred")
        for row in fp_rows
        if row.gtSourceSubject is not None
    }

    tp = len(true_matches)

    fn = len(all_gt - true_matches)

    fp = len(all_inferred - matched_inferred)

    total_gt_relationships = len(all_gt)

    return InferenceResult(
        total_ground_truth_relationships=total_gt_relationships,
        result_tp_fn_query=tp_fn_rows,
        result_fp_query=fp_rows,
        tp=tp,
        fn=fn,
        fp=fp
    )