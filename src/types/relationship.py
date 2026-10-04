


from dataclasses import dataclass, field
from typing import List
from src.types.entity import Entity

@dataclass
class Provenance:

    provenance_id: str
    source_subject_entity: Entity
    source_object_entity: Entity

    subject_document: str
    object_document: str

    chunking_strategy: str
    chunk_size: int
    run_no: str

@dataclass
class Relationship:

    subject: Entity
    predicate: str
    object: Entity

    provenance: List[Provenance] = field(default_factory=list)

@dataclass
class GroundTruthProvenance:

    source_subject_entity: Entity
    source_object_entity: Entity

    subject_document: str
    object_document: str

@dataclass
class GroundTruthRelationship:

    subject: Entity
    predicate: str
    object: Entity

    ground_truth_provenance: List[GroundTruthProvenance]

