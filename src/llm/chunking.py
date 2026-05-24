
from src.types.preprocessing import FlatItemList, ChunkedItemList


def windowChunking(input: FlatItemList, chunk_size = 10) -> ChunkedItemList:
    
    chunks: ChunkedItemList = []
    current_chunk: FlatItemList = []
    current_size = 0
    chunk_id = 0

    for key, value in input:
        
        current_chunk.append((key, value))
        current_size += 1

        if current_size == chunk_size:
            chunks.append((chunk_id, current_chunk))
            chunk_id += 1
            current_chunk = []
            current_size = 0

    if current_chunk:
        chunks.append((chunk_id, current_chunk))

    return chunks

