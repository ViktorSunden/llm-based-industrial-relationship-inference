
from rdflib import Graph
from src.knowledge_graph import get_ground_truth_matches, get_inferrence_matches
from src.types.evaluation import InferenceResult

def provenance_key(row, prefix: str) -> tuple:
    return (
        getattr(row, f"{prefix}CanonicalSubject"),
        getattr(row, f"{prefix}Predicate"),
        getattr(row, f"{prefix}CanonicalObject"),
        getattr(row, f"{prefix}CanonicalSubjectDocument"),
        getattr(row, f"{prefix}CanonicalObjectDocument"),
    )


def evaluate_inference(graph: Graph) -> InferenceResult:

    print("\nStarting evaluation of inferred relationships...")
    print("\nRunning evaluation graph queries...")
    tp_fn_rows = list(get_ground_truth_matches(graph))

    fp_rows = list(get_inferrence_matches(graph))
    print("Finished queries!")

    print("\nCalculating results...")
    all_gt = {
        provenance_key(row, "gt")
        for row in tp_fn_rows
    }
    

    true_matches = {
        provenance_key(row, "gt")
        for row in tp_fn_rows
        if row.inferredCanonicalSubject is not None
    }

    all_inferred = {
        provenance_key(row, "inferred")
        for row in fp_rows
    }
    
    matched_inferred = {
        provenance_key(row, "inferred")
        for row in fp_rows
        if row.gtCanonicalSubject is not None
    }

    tp: int = len(true_matches)

    fn: int = len(all_gt - true_matches)

    fp: int = len(all_inferred - matched_inferred)

    total_gt_relationships = len(all_gt)

    total_inferred_relationships = len(all_inferred)

    precision: float = tp / (tp + fp) if tp + fp else 0.0

    recall: float = tp / (tp + fn) if tp + fp else 0.0

    f1: float = (
        2 * recall * precision / (recall + precision) 
        if precision + recall 
        else 0.0
        )

    print(
        "\nFinished evaluation of inferred relationships:"
        f"\nTotal Ground Truth Relationships: {total_gt_relationships}"
        f"\nTotal Inferred Relationships: {total_inferred_relationships}"
        f"\nPrecision: {precision}"
        f"\nRecall: {recall}"
        f"\nF1: {f1}"
    )

    return InferenceResult(
        evaluation_graph=graph,
        ground_truth_relationships=total_gt_relationships,
        inferred_relationships=total_inferred_relationships,
        precision=precision,
        recall=recall,
        f1_score=f1,
        tp=tp,
        fn=fn,
        fp=fp
    )