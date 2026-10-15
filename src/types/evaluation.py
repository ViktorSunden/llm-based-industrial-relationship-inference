

from dataclasses import dataclass
from rdflib import Graph

@dataclass
class InferenceResult:

    evaluation_graph: Graph

    ground_truth_relationships: int
    inferred_relationships: int

    precision: float
    recall: float
    f1_score: float

    tp: int
    fn: int
    fp: int

@dataclass
class CandidateRemovalResult:

    evaluation_graph: Graph

    removed_relationships: int
