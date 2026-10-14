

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
        You are given two chunks of PATH-VALUE pairs.

        Your task:
        - Identify ONLY relationships between PATH-VALUE pairs represented in Chunk 1 and Chunk 2.
        - Do NOT infer relationships within the same chunk.
        - Each subject and object must correspond to a valid PATH represented in the input.
        - The subject_id and object_id MUST be exact PATH provided by the input context.
        - Do NOT invent, shorten, expand, or reconstruct PATH IDs.
        - Do NOT use a parent path or root object as a PATH unless it is explicitly represented as a valid PATH.
        - If no valid relationships can be inferred, return an empty relationships array.
        - Output only a valid JSON object, with no additional text.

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
                    "predicate": "same_as",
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

