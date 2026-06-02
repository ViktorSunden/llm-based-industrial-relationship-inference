

from src.llm.prompt import create_window_prompt, create_entity_prompt
from src.llm.api import generate_response
from src.types.llm import Response, Prompt
from src.types.chunking import ChunkPair
from src.config.experiment_config import ChunkingMethod

from typing import List

def llm_handler(chunkpairs: List[ChunkPair], strategy: ChunkingMethod) -> List[Response]:  

    responses: List[Response] = []
    prompts: List[Prompt] = []

    if strategy == None:
        raise ValueError("Please define experiment strategy to use llm handler")

    elif strategy == "entity":
        for pair in chunkpairs:
            prompts.append(create_entity_prompt(pair))
    
    elif strategy == "window" or strategy=="full":
        for pair in chunkpairs:
            prompts.append(create_window_prompt(pair))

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
