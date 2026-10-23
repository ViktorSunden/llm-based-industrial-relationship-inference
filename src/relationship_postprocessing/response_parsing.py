
from src.types.postprocessing import ParsedTriple
from src.types.llm import Response
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
import json


# ----------------------------------------------------------
# Parses an LLM response into subject-predicate-object triples.
#
# Each triple preserves the document IDs and chunk IDs associated
# with the inferred relationship to support provenance tracking.
#
# The function expects the LLM response to contain valid JSON
# following the structure specified in the prompt.
#
# The subject_chunk and object_chunk values identify which input
# chunk each entity belongs to, allowing the corresponding document
# IDs and chunk IDs to be assigned to the triple.
# These are retained for provenance
# ----------------------------------------------------------
def parse_response_to_triples(response: Response) -> List[ParsedTriple] | None:

    if not response.response:
        return []

    triples: List[ParsedTriple] = []
    if isinstance(response.response, str):
        data = json.loads(response.response)
    else:
        data = response.response

    for item in data["relationships"]:

        if item["subject_chunk"] == 1 and item["object_chunk"] == 2:
            subject_document = response.chunk1_doc_id
            subject_chunk = response.chunk1_id
            object_document = response.chunk2_doc_id
            object_chunk = response.chunk2_id

        elif item["object_chunk"] == 1 and item["subject_chunk"] == 2:
            subject_document = response.chunk2_doc_id
            subject_chunk = response.chunk2_id
            object_document = response.chunk1_doc_id
            object_chunk = response.chunk1_id

        else:
            print(
                f"\nInvalid chunk id for response between: "
                f"\n{response.chunk1_id} and {response.chunk2_id}: "
                f"\n{item!r}"
                f"\nSkipping triple response"
            )
            continue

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


# ----------------------------------------------------------
# Converts relationships inferred from flattened path-value pairs
# into relationships between entities objects
#
# For window-based and full-document chunking, the LLM returns hierarchical 
# path, value pairs rather than entity IDs. The paths are collapsed
# to their parent entity paths by removing the final path segment.
#
# Relationships that become identical after collapsing are grouped
# using their subject document ID, subject path, predicate, object
# document ID, and object path.
#
# One collapsed relationship is retained for each group. When a group
# contains duplicate relationships, all original inferred relationships in that
# group are retained separately to preserve the original inference
# representations for provenance and logging.
# ----------------------------------------------------------
def collapse_path_to_entity(
        parsed_triples: List[ParsedTriple],
    ) -> Tuple[List[ParsedTriple], List[ParsedTriple]]:

        grouped_triples: Dict[
            Tuple[str, str, str, str, str],
            List[ParsedTriple],
        ] = defaultdict(list)

        for triple in parsed_triples:
            if "." not in triple.subject_id or "." not in triple.object_id:
                print(
                    "\nExpected flattened terminal-value paths containing a dot: "
                    f"\nsubject: {triple.subject_id}, object: {triple.object_id}"
                    "\nSkipping triple as invalid response..."
                    )
                continue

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
                f"\nFound {len(duplicate_relationships)} original terminal-path relationships"
                "that are duplicates of the same entity relationships"
                f"\nCollapsed duplicates into their respective entity relationships"
            )

        return collapsed_relationships, duplicate_relationships