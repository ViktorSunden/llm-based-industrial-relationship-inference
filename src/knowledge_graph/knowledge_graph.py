


from rdflib import Graph, URIRef, Literal
from src.types.relationship import Relationship, Provenance, GraphType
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
    SUBJECT_CHUNK,
    OBJECT_CHUNK
)

class KnowledgeGraph:

    def __init__(self, graph_type: GraphType):
        self.graph = Graph()
        self.graph.bind("ex", EX)
        self.graph_type: GraphType = graph_type

    def entity_uri(self, entity: Entity) -> URIRef:
        return EX[f"entity/{entity.document_id}/{entity.entity_id}"]

    def relationship_uri(self, relationship: Relationship):
        if self.graph_type == "inferred_relationship":
            return EX[
                f"relationship/"
                f"{relationship.subject.entity_id}_"
                f"{relationship.subject.document_id}_"
                f"{relationship.predicate}_"
                f"{relationship.object.entity_id}_"
                f"{relationship.object.document_id}"
            ]
        else:
            return EX[
                f"ground_truth_relationship/"
                f"{relationship.subject.entity_id}_"
                f"{relationship.subject.document_id}_"
                f"{relationship.predicate}_"
                f"{relationship.object.entity_id}_"
                f"{relationship.object.document_id}"
            ]

    def provenance_uri(self, provenance: Provenance):

        if self.graph_type == "inferred_relationship":
            return EX[
                f"provenance/{provenance.provenance_id}"
            ]
        else: 
            return EX[
                f"ground_truth_provenance/{provenance.provenance_id}"
            ]


    def add_relationships(self, relationships: List[Relationship]):

        print(f"\nAdding relationships and provenance to RDF {self.graph_type} graph")
        
        for relationship in relationships:
            self.add_relationship(relationship)

        print(f"Finished graph creation for RDF {self.graph_type} graph")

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

            provenance_uri = self.provenance_uri(provenance)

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

            if provenance.subject_chunk_id is not None:
                self.graph.add((
                    provenance_uri,
                    SUBJECT_CHUNK,
                    Literal(provenance.subject_chunk_id),
                ))

            if provenance.object_chunk_id is not None:
                self.graph.add((
                    provenance_uri,
                    OBJECT_CHUNK,
                    Literal(provenance.object_chunk_id),
                ))


    def serialize(self, path: str):

        self.graph.serialize(
            destination=path,
            format="turtle"
        )

    @classmethod    
    def graph_from_file(cls, path: str, graph_type: GraphType):
        knowledge_graph = cls(graph_type)
        print(f"\nExtracting RDF {graph_type} graph from file path: {path}")
        knowledge_graph.graph.parse(
            source=path,
            format="turtle"
        )
        print(f"Successfully loaded RDF {graph_type} graph from file: {path}")

        return knowledge_graph
