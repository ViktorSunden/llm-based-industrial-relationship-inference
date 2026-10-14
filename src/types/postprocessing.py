

from dataclasses import dataclass

from src.types.entity import Entity


@dataclass
class ParsedTriple:
    subject_document_id: str
    subject_id: str
    predicate: str
    object_document_id: str
    object_id: str
    subject_chunk_id: str
    object_chunk_id:str

@dataclass
class SourceLevelRelationship:
    subject: Entity
    root_subject: Entity
    predicate: str
    object: Entity
    root_object: Entity
    subject_chunk_id: str
    object_chunk_id:str