


from src.types.entity import EntityRegistry, Entity
from src.types.relationship import Relationship, Provenance
from src.preprocessing.parser import load_json_file
from typing import List, Dict

class GroundTruthGenerator:

    def __init__(
            self,
            file_path: str,
            registries: List[EntityRegistry]
        ):

        self.file_path = file_path
        self.registries: Dict[str, EntityRegistry] = {
            registry.get_document_name() + registry.get_document_type(): registry
            for registry in registries
        }
        self.provenance_counter = 0

    def get_entity(self, entity_id: str, document: str) -> Entity:

        if document not in self.registries:
            raise ValueError(
                f"Document not found: {document}"
            )

        registry = self.registries[document]
        
        entity = registry.get_entity_by_id(entity_id)
        
        if entity is None:
            raise ValueError(
                f"Entity '{entity_id}' not found in '{document}'"
            )

        return entity

    def create_relationship(self, relationship: dict) -> Relationship:
        subject_document = relationship["subject_document"]
        predicate = relationship["predicate"]
        object_document = relationship["object_document"]
                    
        subject_entity = self.get_entity(
            relationship["subject_entity"],
            subject_document
        )
        
        object_entity = self.get_entity(
            relationship["object_entity"],
            object_document
        )
        
        provenance: List[Provenance] = []
        
        for prov in relationship["provenance"]:
        
            subject_source_entity = self.get_entity(
                prov["subject_source_entity"],
                subject_document
            )
        
            object_source_entity = self.get_entity(
                prov["object_source_entity"],
                object_document
            )
        
            provenance.append(Provenance(
                self.provenance_counter,
                subject_source_entity,
                object_source_entity,
                subject_document,
                object_document
            ))

            self.provenance_counter += 1
        
        return Relationship(
            subject_entity,
            predicate,
            object_entity,
            provenance
        )
        
    def process_file(self) -> List[Relationship]:

        data = load_json_file(self.file_path)

        json_ground_truth_relationships = data["ground_truth_relationships"]

        ground_truth_relationships: List[Relationship] = []

        for relationship in json_ground_truth_relationships:
            ground_truth_relationships.append(self.create_relationship(relationship))
            
        return ground_truth_relationships

        


        
