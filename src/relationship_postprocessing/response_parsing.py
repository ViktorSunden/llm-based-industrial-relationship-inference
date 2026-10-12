
from src.types.postprocessing import ParsedTriple
from src.types.llm import Response
from typing import List, Dict, Tuple
import json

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


# When using window/full document chunking, path value pairs. The paths are directly connected to a terminal value -> Not entity
# The LLM prompt returns path, predicate, path, the paths need to be collapsed to entities and possible duplicate relationships removed
# An entity id is derived by removing the last dot of the path, then identical relationships are removed through a dict with a key of the relationship
def collapse_path_to_entity(parsed_triples: List[ParsedTriple]) -> List[ParsedTriple]:

    collapsed_triples: Dict[Tuple[str, str, str, str, str], ParsedTriple] = {}

    for triple in parsed_triples:

        if "." not in triple.subject_id or "." not in triple.object_id:
            raise ValueError(
                "Expected flattened terminal-value paths containing a dot: "
                f"{triple.subject_id}, {triple.object_id}"
            )
        
        subject_id = triple.subject_id.rsplit(".", 1)[0]
        object_id = triple.object_id.rsplit(".", 1)[0]

        normalized_triple = ParsedTriple(
            subject_document_id=triple.subject_document_id,
            subject_id=subject_id,
            predicate=triple.predicate,
            object_document_id=triple.object_document_id,
            object_id=object_id
        )

        key = (
            normalized_triple.subject_document_id,
            normalized_triple.subject_id,
            normalized_triple.predicate,
            normalized_triple.object_document_id,
            normalized_triple.object_id
        )

        collapsed_triples[key] = normalized_triple

    return list(collapsed_triples.values())