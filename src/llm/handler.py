

from src.llm.prompt import create_window_prompt, create_entity_prompt
from src.llm.api import generate_response
from src.types.llm import Response, ResponseDict
from src.types.chunking import ChunkPair, ChunkPairDict
from src.types.experiment_config import ChunkingMethod
from src.types.predicates import PredicateSet

from typing import List


def llm_handler(chunk_pairs: ChunkPairDict, strategy: ChunkingMethod, predicate_set: PredicateSet) -> ResponseDict:

    response_dict: ResponseDict = {}

    document_combinations = chunk_pairs.keys()

    print("\nStarting LLM Inference...")

    for doc_pair in document_combinations:

        print(f"\nStarting inference on document pair: {doc_pair}")
        print(f"Number of chunk pairs: {len(chunk_pairs[doc_pair])}")
        
        responses: List[Response] = llm_infer_chunkpairs(chunk_pairs[doc_pair], strategy, predicate_set)

        response_dict[doc_pair] = responses

        print(f"\nCompleted inference on document pair: {doc_pair}")
        print(f"Number of responses: {len(responses)}")

    print(f"\nLLM Inference Completed")
    
    return response_dict

def llm_infer_chunkpairs(chunkpairs: List[ChunkPair], strategy: ChunkingMethod, predicate_set: PredicateSet) -> List[Response]:  

    responses: List[Response] = []

    if strategy is None:
        raise ValueError("Please define chunking strategy to use llm handler")

    for pair in chunkpairs:


        if strategy == ChunkingMethod.ENTITY:
            prompt_text = create_entity_prompt(pair, predicate_set)
    
        else:
            prompt_text = create_window_prompt(pair, predicate_set)

        llm_response = generate_response(prompt_text)

        if llm_response:
            response = Response(
                chunk1_doc_id=pair.left.document_id,
                chunk2_doc_id=pair.right.document_id,
                chunk1_id=pair.left.id,
                chunk2_id=pair.right.id,
                response=llm_response
            )
            responses.append(response)

    return responses
