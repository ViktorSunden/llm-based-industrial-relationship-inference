

from src.types.llm import Prompt
from src.types.chunking import ChunkPair, Chunk



def create_entity_prompt(chunkpair: ChunkPair) -> Prompt:

    chunk1: Chunk = chunkpair.chunk1
    chunk2: Chunk = chunkpair.chunk2

    prompt = f"""
    You are given two chunks of structured entities

    Each entity has:
    - an entity_id
    - a set of attributes

    Your task:
    - Identify ONLY relationships between Chunk 1 and Chunk 2.
    - Do NOT infer relationships within the same chunk.
    - Output only valid triples in the form:
    ((chunknumber, subject_entity_id), predicate, (chunknumber, object_entity_id))

    Available predicates:
    - located_in
    - same_as
    - related_to

    Chunk 1:
    {chunk1.content}

    Chunk 2:
    {chunk2.content}

    Return format:
    - One triple per line
    - No explanation
    """

    return Prompt(chunkpair=chunkpair, payload=prompt)