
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
        You are given two chunks of structured entities.

        Your task:
        - Identify ONLY relationships between entities represented in Chunk 1 and Chunk 2.
        - Do NOT infer relationships between entities within the same chunk.
        - Each subject and object must correspond to an entity explicitly present in either Chunk 1 or Chunk 2.
        - The subject_id and object_id MUST be copied exactly from the entity IDs provided in the input chunks.
        - The subject and object must originate from different chunks.
        - Do NOT invent, shorten, expand, or reconstruct entity IDs.
        - Do NOT use parent paths or root objects as entities unless they are explicitly represented as entities in the input.
        - Infer relationships based on the meaning and attributes of the entities.
        - If no valid relationships can be inferred, return an empty relationships array.
        - Output only a valid JSON object, with no additional text or explanations.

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
                    "subject_id": "entity_id",
                    "predicate": "same_as",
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