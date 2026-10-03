

from src.types.chunking import ChunkPair, Chunk

def format_chunk(chunk: Chunk):
    content = chunk.content
    return "\n".join(
        f"{path} : {value}"
        for path, value in content
    )


def create_window_prompt(chunkpair: ChunkPair) -> str:

    prompt = f"""
    You are given two chunks of key, value pairs

    Your task:
    - Identify ONLY relationships between Chunk 1 and Chunk 2.
    - Do NOT infer relationships within the same chunk.
    - Output a JSON object that contains a relationship array.
    - Each relationship must contain:
        - subject_chunk: integer
        - subject_id: string
        - predicate: string
        - object_chunk: integer
        - object_id: string
    - Return an empty relationships array if no relationships are found.
    - Do not include any additional text or explanations in your response.

    Expected JSON structure:
    {{
        "relationships": [
            {{
                "subject_chunk": 1,
                "subject_id": "key_value_path",
                "predicate": "same_as",
                "object_chunk": 2,
                "object_id": "key_value_path"
            }}
        ]
    }}

    Available predicates:
    - located_in
    - same_as
    - related_to

    Chunk 1:
    {format_chunk(chunkpair.left)}

    Chunk 2:
    {format_chunk(chunkpair.right)}
    """

    return prompt

