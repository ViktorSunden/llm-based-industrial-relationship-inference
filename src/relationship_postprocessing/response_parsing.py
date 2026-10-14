
from src.types.postprocessing import ParsedTriple
from src.types.llm import Response
from typing import List, Dict, Tuple
from collections import defaultdict
import json


#takes an LLM response and parses it into triples of subject, predicate, object
#the triple also preserves the original document ids and chunk ids for generation provenance
#this function expects the llm response to be a valid json format and to follow the structure that the prompt specifies
#a 1 or a 2 is used to connect entity ids after inference, connecting them to their respective chunks
def parse_response_to_triples(response: Response) -> List[ParsedTriple] | None:

    if not response.response:
        return []

    triples: List[ParsedTriple] = []
    if isinstance(response.response, str):
        data = json.loads(response.response)
    else:
        data = response.response

    for item in data["relationships"]:

        if item["subject_chunk"] == 1:
            subject_document = response.chunk1_doc_id
            subject_chunk = response.chunk1_id
            object_document = response.chunk2_doc_id
            object_chunk = response.chunk2_id

        elif item["object_chunk"] == 1:
            subject_document = response.chunk2_doc_id
            subject_chunk = response.chunk2_id
            object_document = response.chunk1_doc_id
            object_chunk = response.chunk1_id

        else:
            raise ValueError(
                f"Invalid chunk id for response between: "
                f"{response.chunk1_id} and {response.chunk2_id}: "
                f"{item!r}"
            )

        triple = ParsedTriple(
            subject_document_id=subject_document,
            subject_id=item["subject_id"],
            predicate=item["predicate"],
            object_document_id=object_document,
            object_id=item["object_id"],
            subject_chunk_id=subject_chunk,
            object_chunk_id=object_chunk,
        )

        triples.append(triple)

    return triples


# When using window/full document chunking, path value pairs. The paths are directly connected to a terminal value -> Not entity
# The LLM prompt returns path, predicate, path, the paths need to be collapsed to entities and possible duplicate relationships removed
# An entity id is derived by removing the last dot of the path, then identical relationships are removed through a dict with a key of the relationship
# All duplicated relationships are saved as their original inferred representation
def collapse_path_to_entity(
        parsed_triples: List[ParsedTriple],
    ) -> Tuple[List[ParsedTriple], List[ParsedTriple]]:

        grouped_triples: Dict[
            Tuple[str, str, str, str, str],
            List[ParsedTriple],
        ] = defaultdict(list)

        for triple in parsed_triples:
            if "." not in triple.subject_id or "." not in triple.object_id:
                raise ValueError(
                    "Expected flattened terminal-value paths containing a dot: "
                    f"{triple.subject_id}, {triple.object_id}"
                )

            subject_id = triple.subject_id.rsplit(".", 1)[0]
            object_id = triple.object_id.rsplit(".", 1)[0]

            key = (
                triple.subject_document_id,
                subject_id,
                triple.predicate,
                triple.object_document_id,
                object_id,
            )

            grouped_triples[key].append(triple)

        collapsed_relationships: List[ParsedTriple] = []
        duplicate_relationships: List[ParsedTriple] = []

        for key, triples in grouped_triples.items():
            subject_document_id, subject_id, predicate, object_document_id, object_id = key

            collapsed_relationships.append(
                ParsedTriple(
                    subject_document_id=subject_document_id,
                    subject_id=subject_id,
                    predicate=predicate,
                    object_document_id=object_document_id,
                    object_id=object_id,
                    subject_chunk_id=triples[0].subject_chunk_id,
                    object_chunk_id=triples[0].object_chunk_id,
                )
            )

            if len(triples) > 1:
                duplicate_relationships.extend(triples)

        if duplicate_relationships:
            print(
                f"\nFound {len(duplicate_relationships)} original relationships "
                "belonging to duplicate groups:"
            )
            for relationship in duplicate_relationships:
                print(relationship)

        return collapsed_relationships, duplicate_relationships