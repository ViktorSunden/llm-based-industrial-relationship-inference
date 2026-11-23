


from src.types.entity import EntityRegistry, Entity
from src.types.relationship import Relationship, Provenance
from src.types.predicates import PredicateSet
from src.utils import load_predicate_set
from src.utils.json_parser import load_json_file
from typing import List, Dict


# ----------------------------------------------------------
# Ground Truth Generator
#
# Loads ground-truth relationships from a JSON file and
# resolves their entity references using the provided entity
# registries.
#
# Validates predicates against the configured predicate set and
# constructs Relationship objects with associated provenance.
# ----------------------------------------------------------
class GroundTruthGenerator:

    def __init__(
            self,
            file_path: str,
            registries: List[EntityRegistry],
            predicate_set_path: str
        ):

        self.file_path = file_path
        self.predicate_set_path = predicate_set_path
        self.registries: Dict[str, EntityRegistry] = {
            registry.get_document_id(): registry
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

    def create_relationship(self, relationship: dict, predicate_set: PredicateSet) -> Relationship:


        subject_document = relationship["subject_document"]
        predicate = relationship["predicate"]
        object_document = relationship["object_document"]

        if predicate not in predicate_set:
            raise ValueError(
                f"Predicate not found in configuration: {predicate}. "
                f"Available predicates: {list(predicate_set)}"
            )
                    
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
                provenance_id=self.provenance_counter,
                source_subject_entity=subject_source_entity,
                source_object_entity=object_source_entity,
                subject_document=subject_document,
                object_document=object_document
            ))

            self.provenance_counter += 1
        
        return Relationship(
            subject_entity,
            predicate,
            object_entity,
            provenance
        )
        
    def process_file(self) -> List[Relationship]:

        predicate_set: PredicateSet = load_predicate_set(self.predicate_set_path)

        data = load_json_file(self.file_path)

        json_ground_truth_relationships = data.get("ground_truth_relationships")

        if not isinstance(json_ground_truth_relationships, list):
            raise TypeError(
                f"Expected 'ground_truth_relationships' to be an array "
                f"in file: {self.file_path}"
            )

        ground_truth_relationships: List[Relationship] = []

        for relationship in json_ground_truth_relationships:
            ground_truth_relationships.append(self.create_relationship(relationship, predicate_set))
            
        return ground_truth_relationships

        


        
