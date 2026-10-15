
from src.types.experiment_config import ChunkingMethod
from src.types.entity import EntityRegistry
from src.types.llm import ResponseDict
from src.types.postprocessing import SourceLevelRelationship, ParsedTriple
from src.types.predicates import PredicateSet
from src.relationship_postprocessing.response_parsing import parse_response_to_triples, collapse_path_to_entity

from typing import List, Tuple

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
        ) -> Tuple[List[SourceLevelRelationship], List[ParsedTriple]]:

    registries_by_id = {
        registry.get_document_id(): registry
        for registry in registries
    }

    source_level_relationships: List[SourceLevelRelationship] = []

    print(f"\nStarting parsing LLM responses and resolving entities...")

    deduplicated_relationships: List[ParsedTriple] = []

    for (doc1_id, doc2_id), document_responses in responses.items():
        if doc1_id not in registries_by_id or doc2_id not in registries_by_id:
            raise ValueError(f"Missing entity registry for document pair: {doc1_id}, {doc2_id}")

        registry_doc1: EntityRegistry = registries_by_id[doc1_id]
        registry_doc2: EntityRegistry = registries_by_id[doc2_id]

        parsed_triples: List[ParsedTriple] = []

        for response in document_responses:
            parsed_triples.extend(parse_response_to_triples(response))

        if chunking_strategy is not ChunkingMethod.ENTITY:
            parsed_triples, removed_duplicates = collapse_path_to_entity(parsed_triples)
            deduplicated_relationships.extend(removed_duplicates)

        for triple in parsed_triples:
            relationship: SourceLevelRelationship = triple_to_entity(triple, registry_doc1, registry_doc2, predicate_set)

            source_level_relationships.append(relationship)

    print(f"\nCompleted response parsing with: {len(source_level_relationships)} source level relationships")

    return source_level_relationships, deduplicated_relationships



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
        predicate_set: PredicateSet
        ) -> SourceLevelRelationship:

    doc1_id = registry_doc1.get_document_id()
    doc2_id = registry_doc2.get_document_id()

    if triple.subject_document_id not in (doc1_id, doc2_id):
        raise ValueError(
            f"Subject document ID '{triple.subject_document_id}' "
            f"does not match either document in the pair: {doc1_id}, {doc2_id}"
        )

    if triple.object_document_id not in (doc1_id, doc2_id):
        raise ValueError(
            f"Object document ID '{triple.object_document_id}' "
            f"does not match either document in the pair: {doc1_id}, {doc2_id}"
        )

    if triple.subject_document_id == triple.object_document_id:
        raise ValueError(
            f"Expected a cross-document relationship, but both entities "
            f"belong to document '{triple.subject_document_id}'"
        )

    if triple.predicate not in predicate_set:
            raise ValueError(
                f"Predicate not found: {triple.predicate} "
                f"in predicates {list(predicate_set)}"
            )

    #resolve entity order
    if triple.subject_document_id == doc1_id:
        subject_registry = registry_doc1
    else:
        subject_registry = registry_doc2

    subject_chunk = triple.subject_chunk_id

    if triple.object_document_id == doc1_id:
        object_registry = registry_doc1
    else:
        object_registry = registry_doc2

    object_chunk = triple.object_chunk_id

    print(
        "\nResolving triple to entities for entity registers:"
        f"\nSubject registry: {subject_registry.get_document_id()} and chunk {subject_chunk}"
        f"\nObject registry: {object_registry.get_document_id()} and chunk {object_chunk}"
    )

    #resolve entities
    subject = subject_registry.get_entity_by_id(triple.subject_id)
    object = object_registry.get_entity_by_id(triple.object_id)


    if subject is None:
        raise ValueError(
            f"Subject entity not found: {triple.subject_id} in registry {subject_registry.get_document_id()}"
        )

    if object is None:
        raise ValueError(
            f"Object entity not found: {triple.object_id} in registry {object_registry.get_document_id()}"
        )

    root_subject = subject_registry.get_entity_by_id(
        subject.root_entity_id
    )

    root_object = object_registry.get_entity_by_id(
        object.root_entity_id
    )

    if root_subject is None:
        raise ValueError(
            f"Root subject entity not found: {subject.root_entity_id} in registry {subject_registry.get_document_id()}"
        )

    if root_object is None:
        raise ValueError(
            f"Root object entity not found: {object.root_entity_id} in registry {object_registry.get_document_id()}"
        )


    return SourceLevelRelationship(
        subject=subject,
        root_subject=root_subject,
        predicate=triple.predicate,
        object=object,
        root_object=root_object,
        subject_chunk_id=subject_chunk,
        object_chunk_id=object_chunk,
    )
