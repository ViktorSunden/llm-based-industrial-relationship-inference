
from rdflib import Graph, URIRef
from itertools import product
from src.types.chunking import ChunkPairDict, Chunk
from src.knowledge_graph.vocabulary import EX, SUBJECT, OBJECT
from src.types.experiment_config import ChunkingMethod

# ----------------------------------------------------------
# Represents candidate relationships removed during chunk-pair
# filtering as an RDF graph.
#
# The class processes removed ChunkPair objects and identifies
# the entities contained in each chunk. For entity-based
# chunking, entity IDs are obtained directly from the chunk.
# For other chunking strategies, entity IDs are derived from
# the paths in the chunk's flat item list.
#
# For each removed chunk pair, the class generates candidate
# entity pairs by taking the Cartesian product of the entity
# IDs from the left and right chunks. Each candidate is
# represented as an RDF resource with explicit SUBJECT and
# OBJECT properties.
#
# Entity pairs are ordered deterministically using their
# document IDs and entity IDs. This ensures that the same
# candidate pair receives the same URI regardless of its
# original ordering, preventing duplicate representations of
# the same subject-object pair.
#
# The class supports serialization of the resulting RDF graph
# to Turtle format. This graph can be combined with the 
# ground truth relationship graph and queried to evaluate
# which relationships may have been removed during candidate
# filtering
# ----------------------------------------------------------
class RemovedRelationshipGraph:

    def __init__(self, removed_pairs: ChunkPairDict, chunking_strategy: ChunkingMethod):

        self.graph = Graph()
        self.graph.bind("ex", EX)
        self.removed_pairs = removed_pairs
        self.chunking_strategy = chunking_strategy

    def get_entity_ids(self, chunk: Chunk):

        if self.chunking_strategy == ChunkingMethod.ENTITY:
            return set(chunk.entity_ids)

        if isinstance(chunk.content, str):
            raise TypeError(
                "Expected FlatItemList(path-value pairs), received string"
            )

        entity_ids = set()

        for path, _ in chunk.content:
            if "." not in path:
                raise ValueError(
                    f"Expected a dotted path, got: {path}"
                )

            entity_ids.add(path.rsplit(".", 1)[0])

        return entity_ids

    def create_graph(self) -> Graph:
        for _, pairs in self.removed_pairs.items():
            for pair in pairs:
                left_ids = self.get_entity_ids(pair.left)
                right_ids = self.get_entity_ids(pair.right)

                for entity_a, entity_b in product(left_ids, right_ids):
                    left = (pair.left.document_id, entity_a)
                    right = (pair.right.document_id, entity_b)

                    first, second = sorted((left, right))

                    subject_uri = self.entity_uri(first[0], first[1])
                    object_uri = self.entity_uri(second[0], second[1])
                    
                    candidate_uri = self.candidate_uri(
                        first[0],
                        first[1],
                        second[0],
                        second[1],
                    )

                    self.graph.add((candidate_uri, SUBJECT, subject_uri))
                    self.graph.add((candidate_uri, OBJECT, object_uri))

        return self.graph

    def entity_uri(self, document_id: str, entity_id: str) -> URIRef:
            return EX[f"entity/{document_id}/{entity_id}"]

        
    def candidate_uri(
            self,
            document_a: str,
            entity_a: str,
            document_b: str,
            entity_b: str,
        ) -> URIRef:
            first, second = sorted([
                (document_a, entity_a),
                (document_b, entity_b),
            ])

            return EX[
                f"possible_relationships/"
                f"{first[0]}_{first[1]}_"
                f"{second[0]}_{second[1]}"
            ]
         

    def serialize(self, path: str):
    
            self.graph.serialize(
                destination=path,
                format="turtle"
            )

