
from src.types.experiment_config import ChunkingMethod
from src.types.entity import EntityRegistry
from src.types.llm import Response, ResponseDict
from src.types.postprocessing import SourceLevelRelationship, ParsedTriple
from src.relationship_postprocessing.response_parsing import parse_response_to_triples, collapse_path_to_entity

from typing import List


def response_to_entities_handler(
        responses: ResponseDict, 
        registries: List[EntityRegistry],
        chunking_strategy: ChunkingMethod
        ) -> List[SourceLevelRelationship]:

    registries_by_id = {
        registry.get_document_id(): registry
        for registry in registries
    }

    source_level_relationships: List[SourceLevelRelationship] = []

    print(f"\nStarting parsing LLM responses and resolving entities...")

    for (doc1_id, doc2_id), document_responses in responses.items():
        if doc1_id not in registries_by_id or doc2_id not in registries_by_id:
            raise ValueError(f"Missing entity registry for document pair: {doc1_id}, {doc2_id}")

        registry_doc1: EntityRegistry = registries_by_id[doc1_id]
        registry_doc2: EntityRegistry = registries_by_id[doc2_id]

        parsed_triples: List[ParsedTriple] = []

        for response in document_responses:
            parsed_triples.extend(parse_response_to_triples(response))

        if chunking_strategy is not ChunkingMethod.ENTITY:
            parsed_triples = collapse_path_to_entity(parsed_triples)

        for triple in parsed_triples:
            relationship: SourceLevelRelationship = triple_to_entity(triple, registry_doc1, registry_doc2)

            source_level_relationships.append(relationship)

    print(f"\nCompleted response parsing with: {len(source_level_relationships)} source level relationships")

    return source_level_relationships


def triple_to_entity(
        triple: ParsedTriple, 
        registry_doc1: EntityRegistry, 
        registry_doc2: EntityRegistry,
        ) -> SourceLevelRelationship:

    if triple.subject_document_id == registry_doc1.document_id:
        subject_registry = registry_doc1
    else:
        subject_registry = registry_doc2

    if triple.object_document_id == registry_doc1.document_id:
        object_registry = registry_doc1
    else:
        object_registry = registry_doc2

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
    )
