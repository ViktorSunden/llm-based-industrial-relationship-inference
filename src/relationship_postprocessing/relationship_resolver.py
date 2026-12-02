
from src.types.experiment_config import ChunkingMethod
from src.types.entity import EntityRegistry
from src.types.llm import ResponseDict
from src.types.postprocessing import SourceLevelRelationship, ParsedTriple
from src.types.predicates import PredicateSet
from src.relationship_postprocessing.response_parsing import parse_response_to_triples, collapse_path_to_entity

from typing import List, Tuple, Optional

# ----------------------------------------------------------
# Response-to-Entity Handler
# Converts LLM responses into SourceLevelRelationships by parsing
# responses, processing duplicate relationships, and resolving entities.
#
# First, creates a mapping from document IDs to their entity registries
# and processes the responses for each document pair independently.
#
# Each LLM response is parsed into subject-predicate-object triples,
# preserving the document and chunk IDs associated with each entity.
#
# For window-based and full-document chunking, terminal-value paths
# are collapsed into entity-level paths by removing the final path segment.
# Relationships with identical subject paths, predicates, and object paths
# are grouped, and their original triples are retained for logging and
# provenance tracking.
#
# The resulting triples are resolved against the corresponding entity
# registries, with their document assignments and predicates validated.
# This resolution and validation is handled by triple_to_entity().
#
# Returns the resolved SourceLevelRelationships and the original ParsedTriples
# removed during duplicate collapsing.
#
# This is the final processing stage in which document-pair ordering
# is used to associate triples with the corresponding entity registries.
# ----------------------------------------------------------
def response_to_entities_handler(
        responses: ResponseDict, 
        registries: List[EntityRegistry],
        chunking_strategy: ChunkingMethod,
        predicate_set: PredicateSet
        ) -> Tuple[List[SourceLevelRelationship], List[ParsedTriple], List[ParsedTriple]]:

    registries_by_id = {
        registry.get_document_id(): registry
        for registry in registries
    }

    source_level_relationships: List[SourceLevelRelationship] = []

    print(f"\nStarting parsing LLM responses and resolving entities...")

    deduplicated_relationships: List[ParsedTriple] = []

    invalid_triples: List[ParsedTriple] = []

    for (doc1_id, doc2_id), document_responses in responses.items():
        
        if doc1_id not in registries_by_id or doc2_id not in registries_by_id:
            raise ValueError(f"Missing entity registry for document pair: {doc1_id}, {doc2_id}")

        registry_doc1: EntityRegistry = registries_by_id[doc1_id]
        registry_doc2: EntityRegistry = registries_by_id[doc2_id]

        print(
            "\nResolving triple to entities for entity registers:"
            f"\nSubject registry: {doc1_id}"
            f"\nObject registry: {doc2_id}"
        )

        parsed_triples: List[ParsedTriple] = []

        for response in document_responses:
            parsed_triples.extend(parse_response_to_triples(response))

        if chunking_strategy in (ChunkingMethod.WINDOW, ChunkingMethod.FULLWINDOW):
            parsed_triples, removed_duplicates = collapse_path_to_entity(parsed_triples)
            deduplicated_relationships.extend(removed_duplicates)

        for triple in parsed_triples:
            relationship: SourceLevelRelationship
            removed_triples: ParsedTriple
            relationship, removed_triples = triple_to_entity(triple, registry_doc1, registry_doc2, predicate_set)

            if removed_triples is not None:
                invalid_triples.append(removed_triples)

            if relationship is not None:
                source_level_relationships.append(relationship)

            

    print(f"\nCompleted response parsing with: {len(source_level_relationships)} source level relationships")

    return source_level_relationships, deduplicated_relationships, invalid_triples



# ----------------------------------------------------------
# Triple-to-Entity Resolution
# Converts a ParsedTriple into a SourceLevelRelationship by resolving
# entity IDs against their corresponding entity registries.
#
# First, validates that the subject and object document IDs belong
# to the provided document pair and that the relationship connects
# entities from different documents.
#
# The predicate is then checked against the configured predicate set.
#
# Next, selects the appropriate registry for the subject and object
# based on their document IDs and resolves both entity IDs.
#
# Finally, resolves the root entity of each entity to preserve the
# hierarchical context of the relationship.
#
# SourceLevelRelationships also retain original ChunkIDs for later use in 
# provenance records
#
# Raises a ValueError if the document assignments, predicate, entity IDs,
# or root entity references are invalid.
#
# Returns a SourceLevelRelationship containing the resolved subject,
# object, their root entities, the predicate, and the originating chunk IDs.
# ----------------------------------------------------------
def triple_to_entity(
    triple: ParsedTriple,
    registry_doc1: EntityRegistry,
    registry_doc2: EntityRegistry,
    predicate_set: PredicateSet,
) -> Tuple[Optional[SourceLevelRelationship], Optional[ParsedTriple]]:

    doc1_id = registry_doc1.get_document_id()
    doc2_id = registry_doc2.get_document_id()

    # Validate document assignments
    if (
        triple.subject_document_id not in (doc1_id, doc2_id)
        or triple.object_document_id not in (doc1_id, doc2_id)
        or triple.subject_document_id == triple.object_document_id
    ):
        print(
            f"\nRejected invalid document assignment: "
            f"\nSubject document: {triple.subject_document_id}"
            f"\nObject document: {triple.object_document_id}"
            f"\nSkipping inferred triple..."
        )
        return None, None

    # Validate predicate
    if triple.predicate not in predicate_set:
        print(f"\nRejected invalid predicate: {triple.predicate}")
        print(f"Skipping inferred triple...")
        return None, None

    # Resolve registries
    subject_registry = (
        registry_doc1
        if triple.subject_document_id == doc1_id
        else registry_doc2
    )
    object_registry = (
        registry_doc1
        if triple.object_document_id == doc1_id
        else registry_doc2
    )

    # Resolve entities
    subject = subject_registry.get_entity_by_id(triple.subject_id)
    object = object_registry.get_entity_by_id(triple.object_id)

    if subject is None or object is None:
        print(
            f"\nRejected unresolved triple: "
            f"\nsubject={triple.subject_id!r} "
            f"\n(found={subject is not None}), "
            f"\nobject={triple.object_id!r} "
            f"\n(found={object is not None})"
        )
        print("Skipping inferred triple...")
        return None, triple

    # Retrieve root entity from registry from subject/object entiities
    root_subject = subject_registry.get_entity_by_id(
        subject.root_entity_id
    )
    root_object = object_registry.get_entity_by_id(
        object.root_entity_id
    )

    if root_subject is None or root_object is None:
        raise ValueError(
            f"Registry error: missing root entity "
            f"for subject_entity: {subject.entity_id} or object_entity: {object.entity_id}"
            f"\n(root_subject found={root_subject is not None}), "
            f"\n(root_object found={root_object is not None})"
        )

    return SourceLevelRelationship(
        subject=subject,
        root_subject=root_subject,
        predicate=triple.predicate,
        object=object,
        root_object=root_object,
        subject_chunk_id=triple.subject_chunk_id,
        object_chunk_id=triple.object_chunk_id,
    ), None