

from dataclasses import dataclass
from src.types.relationship import Relationship
from typing import List, Any

@dataclass
class InferenceResult:

    total_ground_truth_relationships: int

    result_tp_fn_query: List[Any]
    result_fp_query: List[Any]

    tp: int
    fn: int
    fp: int

@dataclass
class CandidateRemovalResult:

    result_removed_relationship_query: List[Any]
    removed_relationships: int


@dataclass
class Result:

    precision: float
    recall: float
    f1_score: float

    tp: int
    fp: int
    fn: int

    inferred_relationships: int

    removed_chunks: int
    removed_relationships: int
