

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
    - Output only valid triples in the form:
    ((chunk_id, subject_key), predicate, (chunk_id, object_key))

    Available predicates:
    - located_in
    - same_as
    - related_to

    Chunk 1:
    {format_chunk(chunkpair.left)}

    Chunk 2:
    {format_chunk(chunkpair.right)}

    Return format:
    - One triple per line
    - No explanation
    """

    return prompt

