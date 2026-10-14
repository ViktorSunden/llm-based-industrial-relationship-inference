
from rdflib import Graph

def get_ground_truth_matches(graph: Graph):
    query = """
        PREFIX ex: <urn:thesis:provenance-graph-ai:>

        SELECT DISTINCT
            ?gtSourceSubject
            ?gtPredicate
            ?gtSourceObject
            ?gtSubjectDocument
            ?gtObjectDocument
            ?inferredSourceSubject
            ?inferredPredicate
            ?inferredSourceObject
            ?inferredSubjectDocument
            ?inferredObjectDocument

        WHERE {

            # Ground-truth relationship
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

            # Matching inferred relationship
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

                FILTER (
                    ?gtPredicate = ?inferredPredicate &&
                    (
                        (
                            ?gtSourceSubject = ?inferredSourceSubject &&
                            ?gtSourceObject = ?inferredSourceObject &&
                            ?gtSubjectDocument = ?inferredSubjectDocument &&
                            ?gtObjectDocument = ?inferredObjectDocument
                        )
                        ||
                        (
                            ?gtSourceSubject = ?inferredSourceObject &&
                            ?gtSourceObject = ?inferredSourceSubject &&
                            ?gtSubjectDocument = ?inferredObjectDocument &&
                            ?gtObjectDocument = ?inferredSubjectDocument &&
                            EXISTS {
                                ?gtPredicate ex:is_symmetric true .
                            }
                        )
                    )
                )
            }
        }
        """
        

    return graph.query(query)

def get_inferrence_matches(graph: Graph):
    query = """
        PREFIX ex: <urn:thesis:provenance-graph-ai:>
        SELECT DISTINCT
            ?inferredSourceSubject
            ?inferredPredicate
            ?inferredSourceObject
            ?inferredSubjectDocument
            ?inferredObjectDocument
            ?gtSourceSubject
            ?gtPredicate
            ?gtSourceObject
            ?gtSubjectDocument
            ?gtObjectDocument

        WHERE {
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

                FILTER (
                    ?gtPredicate = ?inferredPredicate &&
                    (
                        (
                            ?gtSourceSubject = ?inferredSourceSubject &&
                            ?gtSourceObject = ?inferredSourceObject &&
                            ?gtSubjectDocument = ?inferredSubjectDocument &&
                            ?gtObjectDocument = ?inferredObjectDocument
                        )
                        ||
                        (
                            ?gtSourceSubject = ?inferredSourceObject &&
                            ?gtSourceObject = ?inferredSourceSubject &&
                            ?gtSubjectDocument = ?inferredObjectDocument &&
                            ?gtObjectDocument = ?inferredSubjectDocument &&
                            EXISTS {
                                ?gtPredicate ex:is_symmetric true .
                            }
                        )
                    )
                )
            }
        }
        """
    return graph.query(query)

def get_removed_relationship_matches(graph: Graph):
    query = """
        PREFIX ex: <urn:thesis:provenance-graph-ai:>

        SELECT DISTINCT ?gtRelationship ?gtSubject ?gtObject
        WHERE {
            ?candidate
                ex:subject ?candidateSubject ;
                ex:object ?candidateObject .

            FILTER STRSTARTS(
                STR(?candidate),
                "urn:thesis:provenance-graph-ai:possible_relationships/"
            )

            ?gtRelationship
                ex:subject ?gtSubject ;
                ex:object ?gtObject .

            FILTER STRSTARTS(
                STR(?gtRelationship),
                "urn:thesis:provenance-graph-ai:ground_truth_relationship/"
            )

            FILTER (
                (?candidateSubject = ?gtSubject &&
                 ?candidateObject = ?gtObject)
                ||
                (?candidateSubject = ?gtObject &&
                 ?candidateObject = ?gtSubject)
            )
        }
    """
    return graph.query(query)