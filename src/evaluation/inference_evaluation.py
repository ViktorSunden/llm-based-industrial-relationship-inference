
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


# ----------------------------------------------------------
# Inference Evaluation
#
# Evaluates inferred relationships against the ground-truth
# relationships stored in the evaluation knowledge graph.
#
# Calculates true positives, false positives and false
# negatives, and derives precision, recall and F1-score.
#
# Also generates structured representations of matching,
# missing and incorrectly inferred relationships for
# further analysis and experiment logging.
# ----------------------------------------------------------

def evaluate_inference(graph: Graph, removed_invalid_triples: int) -> InferenceResult:

    print("\nStarting evaluation of inferred relationships...")
    print("\nRunning evaluation graph queries...")
    tp_fn_rows = list(get_ground_truth_matches(graph))

    fp_rows = list(get_inferrence_matches(graph))
    print("Finished queries!")

    tp_query_result = true_matches_json(tp_fn_rows)

    fn_query_result = false_negatives_json(tp_fn_rows)

    fp_query_result = false_positives_json(fp_rows)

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

    recall: float = tp / (tp + fn) if tp + fn else 0.0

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
        tp_query_result=tp_query_result,
        fn_query_result=fn_query_result,
        fp_query_result=fp_query_result,
        ground_truth_relationships=total_gt_relationships,
        inferred_relationships=total_inferred_relationships,
        removed_invalid_triples=removed_invalid_triples,
        precision=precision,
        recall=recall,
        f1_score=f1,
        tp=tp,
        fn=fn,
        fp=fp
    )


# counts true positives
def true_matches_json(rows):
    comparisons = []

    for row in rows:
        if row.inferredCanonicalSubject is None:
            continue

        comparisons.append({
            "canonical_relationship": {
                "subject": str(row.gtCanonicalSubject),
                "predicate": str(row.gtPredicate),
                "object": str(row.gtCanonicalObject),
                "subject_document": str(row.gtCanonicalSubjectDocument),
                "object_document": str(row.gtCanonicalObjectDocument),
                "symmetric_predicate": str(row.gtSymmetric),
            },
            "ground_truth": {
                "source_subject": str(row.gtSourceSubject),
                "source_object": str(row.gtSourceObject),
                "subject_document": str(row.gtSubjectDocument),
                "object_document": str(row.gtObjectDocument),
            },
            "inferred": {
                "source_subject": str(row.inferredSourceSubject),
                "source_object": str(row.inferredSourceObject),
                "subject_document": str(row.inferredSubjectDocument),
                "object_document": str(row.inferredObjectDocument),
            },
        })

    return comparisons

# counts false negatives
def false_negatives_json(rows):
    comparisons = []

    for row in rows:
        if row.inferredCanonicalSubject is not None:
            continue

        comparisons.append({
            "canonical_relationship": {
                "subject": str(row.gtCanonicalSubject),
                "predicate": str(row.gtPredicate),
                "object": str(row.gtCanonicalObject),
                "subject_document": str(row.gtCanonicalSubjectDocument),
                "object_document": str(row.gtCanonicalObjectDocument),
                "symmetric_predicate": str(row.gtSymmetric),
            },
            "ground_truth": {
                "source_subject": str(row.gtSourceSubject),
                "source_object": str(row.gtSourceObject),
                "subject_document": str(row.gtSubjectDocument),
                "object_document": str(row.gtObjectDocument),
            },
            "inferred": None,
        })

    return comparisons

# counts false positives
def false_positives_json(rows):
    comparisons = []

    for row in rows:
        if row.gtCanonicalSubject is not None:
            continue

        comparisons.append({
            "canonical_relationship": {
                "subject": str(row.inferredCanonicalSubject),
                "predicate": str(row.inferredPredicate),
                "object": str(row.inferredCanonicalObject),
                "subject_document": str(row.inferredCanonicalSubjectDocument),
                "object_document": str(row.inferredCanonicalObjectDocument),
                "symmetric_predicate": str(row.inferredSymmetric)
            },
            "ground_truth": None,
            "inferred": {
                "source_subject": str(row.inferredSourceSubject),
                "source_object": str(row.inferredSourceObject),
                "subject_document": str(row.inferredSubjectDocument),
                "object_document": str(row.inferredObjectDocument),
            },
        })

    return comparisons
