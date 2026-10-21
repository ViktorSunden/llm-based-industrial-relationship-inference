
from rdflib import Graph, RDF, Literal, XSD

from src.types.predicates import PredicateSet
from src.knowledge_graph.vocabulary import (
    EX,
    IS_SYMMETRIC,
    PREDICATE_DEFINITION,
)

# ----------------------------------------------------------
# Creates an RDF graph representing the predicate definitions
# used by the relationship processing pipeline.
#
# Each predicate is represented as a resource and assigned the
# PREDICATE_DEFINITION type. Its symmetry property is stored
# as an RDF boolean literal.
#
# The predicate graph is combined with the ground-truth and
# inferred-relationship graphs to support symmetry handling
# in SPARQL queries.
# ----------------------------------------------------------
def create_predicate_graph(predicate_set: PredicateSet) -> Graph:
    graph = Graph()
    graph.bind("ex", EX)

    for predicate_name, predicate_spec in predicate_set.items():
        predicate_uri = EX[predicate_name]

        graph.add(
            (predicate_uri, RDF.type, PREDICATE_DEFINITION)
        )

        graph.add(
            (
                predicate_uri,
                IS_SYMMETRIC,
                Literal(predicate_spec.symmetric, datatype=XSD.boolean),
            )
        )

    return graph