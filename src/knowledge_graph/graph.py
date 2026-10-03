


from rdflib import Graph, URIRef, Literal
from src.types.relationship import Provenance, Relationship
from src.knowledge_graph.vocabulary import (
    EX,
    HAS_PROVENANCE,
    SUBJECT,
    PREDICATE,
    OBJECT,
    SOURCE_ENTITY_A,
    SOURCE_ENTITY_B,
    DOCUMENT_A,
    DOCUMENT_B,
    CHUNKING_STRATEGY,
    CHUNK_SIZE,
    RUN_NO
)

class KnowledgeGraph:

    def __init__(self):
        self.graph = Graph()
        self.graph.bind("ex", EX)


    def add_relationship(self, relationship: Relationship):
        subject_uri = URIRef(relationship.subject)
        predicate_uri = URIRef(relationship.predicate)
        object_uri = URIRef(relationship.object)

        self.graph.add(
            (subject_uri, predicate_uri, object_uri)
        )

        relationship_uri = EX[
            f"relationship/"
            f"{relationship.subject}_"
            f"{relationship.predicate}_"
            f"{relationship.object}"
        ]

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
                (relationship_uri, HAS_PROVENANCE, provenance_uri)
            )

            self.graph.add(
                (provenance_uri, 
                 SOURCE_ENTITY_A, 
                 URIRef(provenance.source_entity_a.entity_id))
            )

            self.graph.add(
                (provenance_uri, 
                 SOURCE_ENTITY_B, 
                 URIRef(provenance.source_entity_b.entity_id))
            )

            self.graph.add(
                (provenance_uri, 
                 DOCUMENT_A, EX[
                     f"document/"
                     f"{provenance.document_a.get_file_name()}"
                 ])
            )

            self.graph.add(
                (provenance_uri, DOCUMENT_B, EX[
                    f"document/"
                    f"{provenance.document_b.get_file_name()}"
                ])
            )

            self.graph.add(
                (provenance_uri, 
                 CHUNKING_STRATEGY, 
                 Literal(provenance.chunking_strategy))
            )

            self.graph.add(
                (provenance_uri, 
                 CHUNK_SIZE, 
                 Literal(provenance.chunk_size))
            )

            self.graph.add(
                (provenance_uri, 
                 RUN_NO, 
                 Literal(provenance.run_no))
            )


