

from src.llm.prompt import create_window_prompt, create_entity_prompt
from src.llm.api import generate_response
from src.types.llm import Response
from src.types.chunking import ChunkPair
from src.config.experiment_config import ChunkingMethod

from typing import List

def llm_handler(chunkpairs: List[ChunkPair], strategy: ChunkingMethod) -> List[Response]:  

    responses: List[Response] = []

    if strategy == None:
        raise ValueError("Please define experiment strategy to use llm handler")

    for pair in chunkpairs:


        if strategy == "entity":
            prompt_text = create_entity_prompt(pair)
    
        else:
            prompt_text = create_window_prompt(pair)

        llm_response = generate_response(prompt_text)

        if llm_response:
            response = Response(
                chunk1_doc_id=pair.left.document_id,
                chunk2_doc_id=pair.right.document_id,
                response=llm_response
            )
            responses.append(response)

    return responses
