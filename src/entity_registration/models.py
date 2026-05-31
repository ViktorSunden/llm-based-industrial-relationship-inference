
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
import hashlib

@dataclass
class Entity:

    entity_id: str
    document_id: str

    source_path: str
    root_path: str
    relative_path: str

    root_entity_id: str
    parent_entity_id: str | None

    attributes: List["Attribute"]

    def is_root(self) -> bool:
        return self.entity_id == self.root_entity_id
    
    @staticmethod
    def create_entity_id(document_id: str, source_path: str) -> str:

        value = f"{document_id}:{source_path}"

        return hashlib.sha256(value.encode("utf-8")).hexdigest()

@dataclass
class Attribute:

    name: str
    value: Any



@dataclass
class EntityRegisteration:

    document_id: str

    entities: Dict[str, Entity] = field(default_factory=dict)

    document_entity_by_index: Dict[str, List[str]] = field(default_factory=dict)

    path_index: Dict[tuple[str, str], str] = field(default_factory=dict)

    root_entities: Dict[str, List[str]] = field(default_factory=dict)

    def add_entity(self, entity: Entity):

        if entity.document_id != self.document_id:
            raise ValueError("Entity does not belong to this registry")

        self.entities[entity.entity_id] = entity

        self.document_entity_by_index.setdefault(
            entity.document_id, []
        ).append(entity.entity_id)

        self.path_index[
            (entity.document_id, entity.source_path)
        ] = entity.entity_id

        if entity.is_root():
            self.root_entities.setdefault(
                entity.document_id, []
            ).append(entity.entity_id)

    def add_entities(self, entities: List[Entity]):

        for e in entities:
            if e.document_id != self.document_id:
                raise ValueError("Entity does not belong to this registry")
            self.add_entity(e)

    
    def get_entity_by_id(self, entity_id: str) -> Optional[Entity]:
        return self.entities.get(entity_id)

    def get_entity_by_path(self, document_id: str, source_path: str) -> Optional[Entity]:

        entity_id = self.path_index.get((document_id, source_path))

        if entity_id:
            return self.get_entity_by_id(entity_id)
        return None
    
    def get_entities_by_document(self, document_id: str) -> List[Entity]:

        entity_ids = self.document_entity_by_index.get(document_id, [])

        return [self.entities[entity_id] for entity_id in entity_ids]
    
