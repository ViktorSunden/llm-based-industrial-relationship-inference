
from src.types.postprocessing import ParsedTriple, SourceLevelRelationship
from src.types.llm import Response
from typing import List
import json
from src.types.entity import Entity, EntityRegistry


def parse_response_to_triples(response: Response) -> List[ParsedTriple] | None:

    if not response.response:
        return None

    triples: List[ParsedTriple] = []
    if isinstance(response.response, str):
        data = json.loads(response.response)
    else:
        data = response.response

    for item in data["relationships"]:

        if item["subject_chunk"] == 1:
            subject_document = response.chunk1_doc_id
            object_document = response.chunk2_doc_id
        else:
            subject_document = response.chunk2_doc_id
            object_document = response.chunk1_doc_id

        triple = ParsedTriple(
            subject_document_id=subject_document,
            subject_id=item["subject_id"],
            predicate=item["predicate"],
            object_document_id=object_document,
            object_id=item["object_id"],
        )

        triples.append(triple)

    return triples


def triple_to_entity(
        triple: ParsedTriple, 
        registry_doc1: EntityRegistry, 
        registry_doc2: EntityRegistry 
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
            f"Subject entity not found: {triple.subject_id}"
        )

    if object is None:
        raise ValueError(
            f"Object entity not found: {triple.object_id}"
        )

    root_subject = subject_registry.get_entity_by_id(
        subject.root_entity_id
    )

    root_object = object_registry.get_entity_by_id(
        object.root_entity_id
    )

    if root_subject is None:
        raise ValueError(
            f"Root subject entity not found: {subject.root_entity_id}"
        )

    if root_object is None:
        raise ValueError(
            f"Root object entity not found: {object.root_entity_id}"
        )


    return SourceLevelRelationship(
        subject=subject,
        root_subject=root_subject,
        predicate=triple.predicate,
        object=object,
        root_object=root_object,
    )

def response_to_entities_handler(
        responses: List[Response], 
        registry_doc1: EntityRegistry, 
        registry_doc2: EntityRegistry
        ) -> List[SourceLevelRelationship]:

    parsed_triples: List[ParsedTriple] = []

    source_level_relationships: List[SourceLevelRelationship] = []

    for response in responses:
        parsed_triples.extend(parse_response_to_triples(response))

    for triple in parsed_triples:
        source_level_relationships.append(triple_to_entity(triple, registry_doc1, registry_doc2))

    return source_level_relationships