

from src.llm.prompt import create_window_prompt
from src.llm.api import generate_response
from src.types.llm import Response, Prompt
from src.types.chunking import ChunkedItemList, ChunkPair, Chunk, EntityChunk, EntityChunkedList, EntityChunkPair

from typing import List

def llm_handler(chunkpairs: List[ChunkPair]) -> List[Response]:

    responses: List[Response] = []
    
    prompts: List[Prompt] = [
        create_window_prompt(pair)
        for pair in chunkpairs
    ]

    for prompt in prompts:
        
        chunk1 = prompt.chunkpair.chunk1.document_id
        chunk2 = prompt.chunkpair.chunk2.document_id

        llm_response = generate_response(prompt.payload)

        if llm_response:
            response = Response(
                chunk1_doc_id=chunk1,
                chunk2_doc_id=chunk2,
                response=llm_response
            )
            responses.append(response)

    return responses
