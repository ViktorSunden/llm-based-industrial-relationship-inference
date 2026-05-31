
from src.types.preprocessing import FlatItemList, ChunkedItemList


def windowChunking(input: FlatItemList, chunk_size = 10, stride = 0.5) -> ChunkedItemList:
    
    chunks: ChunkedItemList = []
    
    stride_size = int(chunk_size * stride)

    chunk_id = 0

    for start in range(0, len(input), chunk_size - stride_size):
        
        chunk: FlatItemList = input[start:start + chunk_size]

        if not chunk:
            break

        chunks.append((chunk_id, chunk))
        chunk_id += 1 

        if start + chunk_size >= len(input):
            break

    return chunks

