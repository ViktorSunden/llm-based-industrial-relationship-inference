


from dataclasses import dataclass, field
from typing import List
from src.types.entity import Entity
from src.types.preprocessing import FileData

@dataclass
class Provenance:

    provenance_id: str
    source_entity_a: Entity
    source_entity_b: Entity

    document_a: str
    document_b: str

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
class GroundTruthRelationship:

    subject: Entity
    predicate: str
    object: Entity

    source_entity_a: Entity
    source_entity_b: Entity