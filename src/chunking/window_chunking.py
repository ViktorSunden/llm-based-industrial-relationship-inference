
from src.types.preprocessing import FlatItemList
from src.chunking.models import Chunk, ChunkedItemList
from src.preprocessing.models import FileData
from typing import List

def windowChunking(input: FileData, chunk_size = 10, stride = 0.5, no_chunks: bool = False) -> ChunkedItemList:

    if no_chunks:
        return ChunkedItemList(document_id=input.id_hash, chunks=[Chunk(id=0, content=input.get_normalized_data())])

    normalized_input: FlatItemList = input.get_normalized_data()
    
    doc_id = input.id_hash

    chunks: List[Chunk] = []
    
    stride_size = int(chunk_size * stride)

    chunk_id = 0

    for start in range(0, len(normalized_input), chunk_size - stride_size):
        
        chunk: FlatItemList = normalized_input[start:start + chunk_size]

        if not chunk:
            break

        chunks.append(Chunk(id=chunk_id, content=chunk))
        chunk_id += 1 

        if start + chunk_size >= len(normalized_input):
            break

    return ChunkedItemList(document_id=doc_id, chunks=chunks)

