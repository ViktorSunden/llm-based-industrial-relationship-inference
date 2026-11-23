
# ----------------------------------------------------------
# Knowledge Graph/RDF Graph Queries
#
# Contains SPARQL queries used to retrieve and match
# ground-truth, inferred and removed relationships from
# the knowledge graph during evaluation.
#
# Relationship matching accounts for symmetric predicates
# by canonicalizing subject and object entities.
# ----------------------------------------------------------

from rdflib import Graph

# ----------------------------------------------------------
# Retrieves ground-truth relationships and their matching inferred relationships.
# ----------------------------------------------------------
def get_ground_truth_matches(graph: Graph):
    query = """
        PREFIX ex: <urn:thesis:provenance-graph-ai:>

        SELECT DISTINCT
            ?gtCanonicalSubject
            ?gtPredicate
            ?gtCanonicalObject
            ?gtCanonicalSubjectDocument
            ?gtCanonicalObjectDocument
            ?inferredCanonicalSubject
            ?inferredPredicate
            ?inferredCanonicalObject
            ?inferredCanonicalSubjectDocument
            ?inferredCanonicalObjectDocument
            ?gtSourceSubject
            ?gtSourceObject
            ?gtSubjectDocument
            ?gtObjectDocument
            ?inferredSourceSubject
            ?inferredSourceObject
            ?inferredSubjectDocument
            ?inferredObjectDocument
            ?gtSymmetric

        WHERE {
            # Ground-truth relationship and provenance
            ?gtRelationship
                ex:predicate ?gtPredicate ;
                ex:has_provenance ?gtProvenance .

            ?gtProvenance
                ex:source_subject_entity ?gtSourceSubject ;
                ex:source_object_entity ?gtSourceObject ;
                ex:subject_document ?gtSubjectDocument ;
                ex:object_document ?gtObjectDocument .

            FILTER STRSTARTS(
                STR(?gtRelationship),
                "urn:thesis:provenance-graph-ai:ground_truth_relationship/"
            )

            BIND(
                EXISTS { ?gtPredicate ex:is_symmetric true }
                AS ?gtSymmetric
            )

            BIND(
                IF(
                    ?gtSymmetric &&
                    STR(?gtObjectDocument) < STR(?gtSubjectDocument),
                    ?gtSourceObject,
                    ?gtSourceSubject
                )
                AS ?gtCanonicalSubject
            )

            BIND(
                IF(
                    ?gtSymmetric &&
                    STR(?gtObjectDocument) < STR(?gtSubjectDocument),
                    ?gtSourceSubject,
                    ?gtSourceObject
                )
                AS ?gtCanonicalObject
            )

            BIND(
                IF(
                    ?gtSymmetric &&
                    STR(?gtObjectDocument) < STR(?gtSubjectDocument),
                    ?gtObjectDocument,
                    ?gtSubjectDocument
                )
                AS ?gtCanonicalSubjectDocument
            )

            BIND(
                IF(
                    ?gtSymmetric &&
                    STR(?gtObjectDocument) < STR(?gtSubjectDocument),
                    ?gtSubjectDocument,
                    ?gtObjectDocument
                )
                AS ?gtCanonicalObjectDocument
            )

            # Optional matching inferred relationship
            OPTIONAL {
                ?inferredRelationship
                    ex:predicate ?inferredPredicate ;
                    ex:has_provenance ?inferredProvenance .

                ?inferredProvenance
                    ex:source_subject_entity ?inferredSourceSubject ;
                    ex:source_object_entity ?inferredSourceObject ;
                    ex:subject_document ?inferredSubjectDocument ;
                    ex:object_document ?inferredObjectDocument .

                FILTER STRSTARTS(
                    STR(?inferredRelationship),
                    "urn:thesis:provenance-graph-ai:relationship/"
                )

                BIND(
                    EXISTS { ?inferredPredicate ex:is_symmetric true }
                    AS ?inferredSymmetric
                )

                BIND(
                    IF(
                        ?inferredSymmetric &&
                        STR(?inferredObjectDocument) < STR(?inferredSubjectDocument),
                        ?inferredSourceObject,
                        ?inferredSourceSubject
                    )
                    AS ?inferredCanonicalSubject
                )

                BIND(
                    IF(
                        ?inferredSymmetric &&
                        STR(?inferredObjectDocument) < STR(?inferredSubjectDocument),
                        ?inferredSourceSubject,
                        ?inferredSourceObject
                    )
                    AS ?inferredCanonicalObject
                )

                BIND(
                    IF(
                        ?inferredSymmetric &&
                        STR(?inferredObjectDocument) < STR(?inferredSubjectDocument),
                        ?inferredObjectDocument,
                        ?inferredSubjectDocument
                    )
                    AS ?inferredCanonicalSubjectDocument
                )

                BIND(
                    IF(
                        ?inferredSymmetric &&
                        STR(?inferredObjectDocument) < STR(?inferredSubjectDocument),
                        ?inferredSubjectDocument,
                        ?inferredObjectDocument
                    )
                    AS ?inferredCanonicalObjectDocument
                )

                FILTER (
                    ?gtPredicate = ?inferredPredicate &&
                    ?gtSymmetric = ?inferredSymmetric &&
                    ?gtCanonicalSubject = ?inferredCanonicalSubject &&
                    ?gtCanonicalObject = ?inferredCanonicalObject &&
                    ?gtCanonicalSubjectDocument = ?inferredCanonicalSubjectDocument &&
                    ?gtCanonicalObjectDocument = ?inferredCanonicalObjectDocument
                )
            }
        }
    """
    return graph.query(query)


# ----------------------------------------------------------
# Retrieves inferred relationships and their matching ground-truth relationships.
# ----------------------------------------------------------
def get_inferrence_matches(graph: Graph):
    query = """
        PREFIX ex: <urn:thesis:provenance-graph-ai:>

        SELECT DISTINCT
            ?inferredCanonicalSubject
            ?inferredPredicate
            ?inferredCanonicalObject
            ?inferredCanonicalSubjectDocument
            ?inferredCanonicalObjectDocument
            ?gtCanonicalSubject
            ?gtPredicate
            ?gtCanonicalObject
            ?gtCanonicalSubjectDocument
            ?gtCanonicalObjectDocument
            ?gtSourceSubject
            ?gtSourceObject
            ?gtSubjectDocument
            ?gtObjectDocument
            ?inferredSourceSubject
            ?inferredSourceObject
            ?inferredSubjectDocument
            ?inferredObjectDocument
            ?inferredSymmetric

        WHERE {
            # Inferred relationship and provenance
            ?inferredRelationship
                ex:predicate ?inferredPredicate ;
                ex:has_provenance ?inferredProvenance .

            ?inferredProvenance
                ex:source_subject_entity ?inferredSourceSubject ;
                ex:source_object_entity ?inferredSourceObject ;
                ex:subject_document ?inferredSubjectDocument ;
                ex:object_document ?inferredObjectDocument .

            FILTER STRSTARTS(
                STR(?inferredRelationship),
                "urn:thesis:provenance-graph-ai:relationship/"
            )

            BIND(
                EXISTS { ?inferredPredicate ex:is_symmetric true }
                AS ?inferredSymmetric
            )

            BIND(
                IF(
                    ?inferredSymmetric &&
                    STR(?inferredObjectDocument) < STR(?inferredSubjectDocument),
                    ?inferredSourceObject,
                    ?inferredSourceSubject
                )
                AS ?inferredCanonicalSubject
            )

            BIND(
                IF(
                    ?inferredSymmetric &&
                    STR(?inferredObjectDocument) < STR(?inferredSubjectDocument),
                    ?inferredSourceSubject,
                    ?inferredSourceObject
                )
                AS ?inferredCanonicalObject
            )

            BIND(
                IF(
                    ?inferredSymmetric &&
                    STR(?inferredObjectDocument) < STR(?inferredSubjectDocument),
                    ?inferredObjectDocument,
                    ?inferredSubjectDocument
                )
                AS ?inferredCanonicalSubjectDocument
            )

            BIND(
                IF(
                    ?inferredSymmetric &&
                    STR(?inferredObjectDocument) < STR(?inferredSubjectDocument),
                    ?inferredSubjectDocument,
                    ?inferredObjectDocument
                )
                AS ?inferredCanonicalObjectDocument
            )

            # Optional matching ground-truth relationship
            OPTIONAL {
                ?gtRelationship
                    ex:predicate ?gtPredicate ;
                    ex:has_provenance ?gtProvenance .

                ?gtProvenance
                    ex:source_subject_entity ?gtSourceSubject ;
                    ex:source_object_entity ?gtSourceObject ;
                    ex:subject_document ?gtSubjectDocument ;
                    ex:object_document ?gtObjectDocument .

                FILTER STRSTARTS(
                    STR(?gtRelationship),
                    "urn:thesis:provenance-graph-ai:ground_truth_relationship/"
                )

                BIND(
                    EXISTS { ?gtPredicate ex:is_symmetric true }
                    AS ?gtSymmetric
                )

                BIND(
                    IF(
                        ?gtSymmetric &&
                        STR(?gtObjectDocument) < STR(?gtSubjectDocument),
                        ?gtSourceObject,
                        ?gtSourceSubject
                    )
                    AS ?gtCanonicalSubject
                )

                BIND(
                    IF(
                        ?gtSymmetric &&
                        STR(?gtObjectDocument) < STR(?gtSubjectDocument),
                        ?gtSourceSubject,
                        ?gtSourceObject
                    )
                    AS ?gtCanonicalObject
                )

                BIND(
                    IF(
                        ?gtSymmetric &&
                        STR(?gtObjectDocument) < STR(?gtSubjectDocument),
                        ?gtObjectDocument,
                        ?gtSubjectDocument
                    )
                    AS ?gtCanonicalSubjectDocument
                )

                BIND(
                    IF(
                        ?gtSymmetric &&
                        STR(?gtObjectDocument) < STR(?gtSubjectDocument),
                        ?gtSubjectDocument,
                        ?gtObjectDocument
                    )
                    AS ?gtCanonicalObjectDocument
                )

                FILTER (
                    ?gtPredicate = ?inferredPredicate &&
                    ?gtSymmetric = ?inferredSymmetric &&
                    ?gtCanonicalSubject = ?inferredCanonicalSubject &&
                    ?gtCanonicalObject = ?inferredCanonicalObject &&
                    ?gtCanonicalSubjectDocument = ?inferredCanonicalSubjectDocument &&
                    ?gtCanonicalObjectDocument = ?inferredCanonicalObjectDocument
                )
            }
        }
    """
    return graph.query(query)

# ----------------------------------------------------------
# Retrieves possible removed candidate relationships and their matching ground-truth relationships.
# ----------------------------------------------------------
def get_removed_relationship_matches(graph: Graph):
    query = """
        PREFIX ex: <urn:thesis:provenance-graph-ai:>

        SELECT DISTINCT
            ?gtRelationship
            ?gtSubject
            ?gtObject
            ?gtSourceSubject
            ?gtSourceObject
        WHERE {
            ?candidate
                ex:subject ?candidateSubject ;
                ex:object ?candidateObject .

            FILTER STRSTARTS(
                STR(?candidate),
                "urn:thesis:provenance-graph-ai:possible_relationships/"
            )

            ?gtRelationship
                ex:has_provenance ?provenance .

            FILTER STRSTARTS(
                STR(?gtRelationship),
                "urn:thesis:provenance-graph-ai:ground_truth_relationship/"
            )

            ?provenance
                ex:source_subject_entity ?gtSourceSubject ;
                ex:source_object_entity ?gtSourceObject .

            ?gtRelationship
                ex:subject ?gtSubject ;
                ex:object ?gtObject .

            FILTER (
                (?candidateSubject = ?gtSourceSubject &&
                 ?candidateObject = ?gtSourceObject)
                ||
                (?candidateSubject = ?gtSourceObject &&
                 ?candidateObject = ?gtSourceSubject)
            )
        }
    """
    return graph.query(query)