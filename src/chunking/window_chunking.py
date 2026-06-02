
from src.types.preprocessing import FlatItemList, FileData
from src.types.chunking import Chunk, ChunkedItemList

from typing import List

def windowChunking(input: FileData, chunk_size = 10, no_chunks: bool = False) -> ChunkedItemList:

    if no_chunks:
        return ChunkedItemList(document_id=input.id_hash, chunks=[Chunk(id=0, content=input.get_normalized_data())])

    normalized_input: FlatItemList = input.get_normalized_data()
    
    doc_id = input.id_hash

    chunks: List[Chunk] = []

    chunk_id = 0

    for start in range(0, len(normalized_input), chunk_size):
        
        chunk: FlatItemList = normalized_input[start:start + chunk_size]

        if not chunk:
            break

        chunks.append(Chunk(id=doc_id + ":" + str(chunk_id), document_id=doc_id, content=chunk))
        chunk_id += 1 

        if start + chunk_size >= len(normalized_input):
            break

    return ChunkedItemList(document_id=doc_id, chunks=chunks)

