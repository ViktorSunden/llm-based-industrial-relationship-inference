
from src.types.chunking import ChunkPair



def create_entity_prompt(chunkpair: ChunkPair) -> str:

    prompt = f"""
    You are given two chunks of structured entities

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
                "subject_id": "entity_id",
                "predicate": "same_as",
                "object_chunk": 2,
                "object_id": "entity_id"
            }}
        ]
    }}
    
    Available predicates:
    - located_in
    - same_as
    - related_to

    Chunk 1:
    {chunkpair.left.content}

    Chunk 2:
    {chunkpair.right.content}
    """

    return prompt