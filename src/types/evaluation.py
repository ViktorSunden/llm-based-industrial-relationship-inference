

from dataclasses import dataclass
from rdflib import Graph
from typing import Any, List, Dict

@dataclass
class InferenceResult:

    evaluation_graph: Graph

    tp_query_result: List[Dict[str, Any]]
    fn_query_result: List[Dict[str, Any]]
    fp_query_result: List[Dict[str, Any]]

    ground_truth_relationships: int
    inferred_relationships: int
    removed_invalid_triples: int

    precision: float
    recall: float
    f1_score: float

    tp: int
    fn: int
    fp: int

@dataclass
class CandidateRemovalResult:

    evaluation_graph: Graph

    removed_relationships_query_result: List[Dict[str, Any]]

    removed_pairs: int

    total_pairs: int

    removed_relationships: int
