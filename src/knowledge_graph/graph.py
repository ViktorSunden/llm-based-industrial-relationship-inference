


from rdflib import Graph, URIRef, Literal
from src.types.relationship import Relationship
from src.types.entity import Entity
from typing import List
from src.knowledge_graph.vocabulary import (
    EX,
    HAS_PROVENANCE,
    SUBJECT,
    PREDICATE,
    OBJECT,
    SOURCE_SUBJECT_ENTITY,
    SOURCE_OBJECT_ENTITY,
    SUBJECT_DOCUMENT,
    OBJECT_DOCUMENT,
    CHUNKING_STRATEGY,
    CHUNK_SIZE,
    RUN_NO
)

class KnowledgeGraph:

    def __init__(self):
        self.graph = Graph()
        self.graph.bind("ex", EX)

    def entity_uri(self, entity: Entity) -> URIRef:
        return EX[f"entity/{entity.document_id}/{entity.entity_id}"]

    def relationship_uri(self, relationship: Relationship):
        return EX[
            f"relationship/"
            f"{relationship.subject.entity_id}_"
            f"{relationship.predicate}_"
            f"{relationship.object.entity_id}"
        ]

    def add_relationships(self, relationships: List[Relationship]):
        for relationship in relationships:
            self.add_relationship(relationship)

    def add_relationship(self, relationship: Relationship):

        subject_uri = self.entity_uri(relationship.subject)
        object_uri = self.entity_uri(relationship.object)
        predicate_uri = EX[relationship.predicate]

        self.graph.add(
            (subject_uri, predicate_uri, object_uri)
        )

        relationship_uri = self.relationship_uri(relationship)

        self.graph.add(
            (relationship_uri, SUBJECT, subject_uri)
        )

        self.graph.add(
            (relationship_uri, PREDICATE, predicate_uri)
        )

        self.graph.add(
            (relationship_uri, OBJECT, object_uri)
        )   

        for provenance in relationship.provenance:

            provenance_uri = EX[
                f"provenance/{provenance.provenance_id}"
            ]

            self.graph.add(
                (
                    relationship_uri, 
                    HAS_PROVENANCE, 
                    provenance_uri
                )
            )

            self.graph.add(
                (
                    provenance_uri, 
                    SOURCE_SUBJECT_ENTITY, 
                    self.entity_uri(provenance.source_subject_entity)
                )
            )   

            self.graph.add(
                (
                    provenance_uri, 
                    SOURCE_OBJECT_ENTITY, 
                    self.entity_uri(provenance.source_object_entity)
                )
            )

            self.graph.add(
                (
                    provenance_uri, 
                    SUBJECT_DOCUMENT, 
                    EX[f"document/{provenance.subject_document}"]
                )
            )

            self.graph.add(
                (
                    provenance_uri, 
                    OBJECT_DOCUMENT, 
                    EX[f"document/{provenance.object_document}"]
                )
            )

            self.graph.add(
                (
                    provenance_uri, 
                    CHUNKING_STRATEGY, 
                    Literal(provenance.chunking_strategy)
                )
            )

            self.graph.add(
                (
                    provenance_uri, 
                    CHUNK_SIZE, 
                    Literal(provenance.chunk_size)
                )
            )

            self.graph.add(
                (
                    provenance_uri, 
                    RUN_NO, 
                    Literal(provenance.run_no)
                )
            )

    def serialize(self, path: str):

        self.graph.serialize(
            destination=path,
            format="turtle"
        )

    @classmethod    
    def graph_from_file(self, path: str):
        knowledge_graph = self()

        knowledge_graph.graph.parse(
            source=path,
            format="turle"
        )

        return knowledge_graph
