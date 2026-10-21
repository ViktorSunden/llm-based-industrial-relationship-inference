
from src.types.chunking import ChunkPair
from src.types.predicates import PredicateSet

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
# with its allowed predicate set for entity based chunking
#
# LLM expected to return a JSON array of inferred relationships
# ----------------------------------------------------------
def create_entity_prompt(chunkpair: ChunkPair, predicate_set: PredicateSet) -> str:

    prompt = f"""
        You are given two chunks of structured entities from different industrial documents.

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
        - Subject and object IDs must be copied exactly from entity ids in the input chunks.
        - If no relationship is sufficiently supported, return an empty relationships array.
        - Output only valid JSON, with no additional text or explanations.
        - Infer relationships only when supported by explicit references, assignments, or descriptive evidence.
        - Matching properties alone do not establish a relationship.

        Each relationship must contain:
        - subject_chunk: integer (1 or 2)
        - subject_id: string
        - predicate: string
        - object_chunk: integer (1 or 2)
        - object_id: string

        Expected JSON structure:
        {{
            "relationships": [
                {{
                    "subject_chunk": 1,
                    "subject_id": "entity_id",
                    "predicate": "PREDEFINED_PREDICATE",
                    "object_chunk": 2,
                    "object_id": "entity_id"
                }}
            ]
        }}

        Available predicates:
        {format_predicates_for_prompt(predicate_set)}

        Chunk 1:
        {chunkpair.left.content}

        Chunk 2:
        {chunkpair.right.content}
        """

    return prompt