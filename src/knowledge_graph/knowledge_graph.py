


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

# ----------------------------------------------------------
# Manages the representation of relationships and their
# associated provenance records in an RDF graph.
#
# The class converts Relationship and Provenance objects into
# RDF triples, using URIs to identify entities, relationships,
# documents, and provenance records.
#
# Relationships are represented both as direct RDF triples
# and as separate RDF resources with explicit subject,
# predicate, and object properties. Provenance resources are
# linked to their corresponding relationships and preserve
# information about the source entities, documents, and chunks.
#
# The class also supports serialization of the RDF graph to
# Turtle format and loading RDF data from a Turtle file.
#
# Helper methods generate URIs for the different resource
# types, with relationship and provenance URIs determined
# in part by the graph type.
#
# This class is used to construct RDF graphs for both ground truth relationships
# and inferred relationships
#
# RDF conceptual schema:
#
#   Entity   ──    predicate    ──>  Entity
#      ▲                                ▲
#      │                                │
#      └── Relationship Resource ───────┘
#                │
#                │ HAS_PROVENANCE
#                ▼
#           Provenance Resource
#                │
#                ├── SOURCE_SUBJECT_ENTITY ──> Entity
#                ├── SOURCE_OBJECT_ENTITY  ──> Entity
#                ├── SUBJECT_DOCUMENT      ──> Document
#                ├── OBJECT_DOCUMENT       ──> Document
#                ├── SUBJECT_CHUNK         ──> Chunk ID (literal)
#                └── OBJECT_CHUNK          ──> Chunk ID (literal)
# ----------------------------------------------------------
class KnowledgeGraph:

    def __init__(self, graph_type: GraphType):
        self.graph = Graph()
        self.graph.bind("ex", EX)
        self.graph_type: GraphType = graph_type

    # ----------------------------------------------------------
    # Creates a common entity uri representation
    # ----------------------------------------------------------
    def entity_uri(self, entity: Entity) -> URIRef:
        return EX[f"entity/{entity.document_id}/{entity.entity_id}"]

    # ----------------------------------------------------------
    # Creates a root relationship uri
    # Different ones for inferred_relationship graph or
    # ground_truth graph
    # ----------------------------------------------------------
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

    # ----------------------------------------------------------
    # Creates a provenance uri
    # Different ones for inferred_relationship graph or
    # ground_truth graph
    # ----------------------------------------------------------
    def provenance_uri(self, provenance: Provenance):

        if self.graph_type == "inferred_relationship":
            return EX[
                f"provenance/{provenance.provenance_id}"
            ]
        else: 
            return EX[
                f"ground_truth_provenance/{provenance.provenance_id}"
            ]

    # ----------------------------------------------------------
    # adds multiple Relationships into the Graph
    # ----------------------------------------------------------
    def add_relationships(self, relationships: List[Relationship]):

        print(f"\nAdding relationships and provenance to RDF {self.graph_type} graph")
        
        for relationship in relationships:
            self.add_relationship(relationship)

        print(f"Finished graph creation for RDF {self.graph_type} graph")


    # ----------------------------------------------------------
    # Adds a Relationship and its associated Provenance records
    # to the RDF graph.
    #
    # First, adds the relationship as a direct RDF triple using
    # its subject, predicate, and object URIs. This allows the
    # relationship to be queried directly as a graph statement.
    #
    # Next, represents the Relationship as a separate RDF resource
    # and records its subject, predicate, and object as explicit
    # properties. This provides a resource to which provenance
    # information can be attached.
    #
    # For each Provenance record, creates a provenance resource
    # and links it to the corresponding Relationship using
    # HAS_PROVENANCE. The provenance resource records the source
    # subject and object entities, their document references, and
    # their chunk IDs when available.
    #
    # Entity, relationship, and provenance URIs are generated
    # using the helper methods. Document references
    # are represented as URIs, while chunk IDs are stored as RDF
    # literals. Chunk properties are only added when their IDs
    # are not None.
    #
    # All triples are added to the existing RDF graph.
    # ----------------------------------------------------------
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


    # ----------------------------------------------------------
    # serializes the RDF Graph of the KnowledgeGraph object into a 
    # .ttl file
    # ----------------------------------------------------------
    def serialize(self, path: str):

        self.graph.serialize(
            destination=path,
            format="turtle"
        )

    # ----------------------------------------------------------
    # loads a .ttl file into an RDF Graph object then returns
    # a KnowledgeGraph object
    # uses GraphType: "inferred_relationship" or "ground_truth"
    # ----------------------------------------------------------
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
