
from dataclasses import dataclass, field
from typing import List, Literal, Optional
from src.types.entity import Entity

GraphType = Literal["inferred_relationship", "ground_truth"]

@dataclass
class Provenance:

    provenance_id: str
    source_subject_entity: Entity
    source_object_entity: Entity

    subject_document: str
    object_document: str

    subject_chunk_id: Optional[str] = None
    object_chunk_id: Optional[str] = None

@dataclass
class Relationship:

    subject: Entity
    predicate: str
    object: Entity

    provenance: List[Provenance] = field(default_factory=list)
