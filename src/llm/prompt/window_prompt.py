

from src.types.chunking import ChunkPair, Chunk
from src.types.predicates import PredicateSet

# ----------------------------------------------------------
# Formats the path,value pairs of a chunk into a prompt string representation
# ----------------------------------------------------------
def format_chunk(chunk: Chunk):
    content = chunk.content
    return "\n".join(
        f"{path} : {value}"
        for path, value in content
    )

# ----------------------------------------------------------
# Formats the selected predicates into a prompt string representation
# ----------------------------------------------------------
def format_predicates_for_prompt(predicate_set: PredicateSet) -> str:
    return "\n".join(
        f'- {predicate}'
        for predicate in predicate_set
    )

# ----------------------------------------------------------
# Creates a prompt for inferring relationships between two chunks
# with its allowed predicate set for window based chunking
#
# LLM expected to return a JSON array of inferred relationships
# ----------------------------------------------------------
def create_window_prompt(chunkpair: ChunkPair, predicate_set: PredicateSet) -> str:

    prompt = f"""
        You are given two chunks of PATH-VALUE pairs from different industrial documents.

        Your task is to infer meaningful relationships between entities in Chunk 1 and Chunk 2.

        Rules:
        - Infer relationships only across the two provided chunks
        - Never infer relationships within the same chunk
        - If subject_chunk is 1, object_chunk must be 2.
        - If subject_chunk is 2, object_chunk must be 1.
        - Chunk numbers refer to the provided chunks, not JSON array indices,
        submodel indices, entity paths, or entity IDs.
        - Relationships may be inferred in either direction. The subject may come from either chunk, depending on the relationship's meaning.
        - Do not let chunk order determine relationship direction.
        - Use ONLY the predefined predicates below. Do not invent or modify predicates.
        - Subject and object IDs must be exact PATHs from the input. Do not invent or reconstruct paths.
        - Use the most specific paths that directly support the relationship.
        - If no relationship is sufficiently supported, return an empty relationships array.
        - Output only valid JSON, with no additional text.
        - Infer relationships only when supported by explicit references, assignments, or descriptive evidence.
        - Matching properties alone do not establish a relationship.

        Each relationship must contain:
        - subject_chunk: integer
        - subject_id: string
        - predicate: string
        - object_chunk: integer
        - object_id: string

        Expected JSON structure:
        {{
            "relationships": [
                {{
                    "subject_chunk": 1,
                    "subject_id": "PATH",
                    "predicate": "PREDEFINED_PREDICATE",
                    "object_chunk": 2,
                    "object_id": "PATH"
                }}
            ]
        }}

        Available predicates:
        {format_predicates_for_prompt(predicate_set)}

        Chunk 1:
        {format_chunk(chunkpair.left)}

        Chunk 2:
        {format_chunk(chunkpair.right)}
        """

    return prompt

