
from src.types.preprocessing import FlatItemList, FileData
from src.types.chunking import Chunk

from typing import List

def windowChunking(input: FileData, chunk_size = 10, no_chunks: bool = False) -> List[Chunk]:

    chunks: List[Chunk] = []

    doc_id = input.document_id

    normalized_input: FlatItemList = input.get_normalized_data()

    if no_chunks:

        print(f"\nStarting full-document chunking: {doc_id}")
        chunk = Chunk(id=doc_id + ":0", document_id=doc_id, content=normalized_input)

        chunks.append(chunk)

        print(f"Completed full-document chunking for: {doc_id}")
        print(f"Generated chunks: {len(chunks)}")

        return chunks
    
    chunk_id = 0

    print(f"\nStarting window chunking: {doc_id}")

    for start in range(0, len(normalized_input), chunk_size):
        
        chunk: FlatItemList = normalized_input[start:start + chunk_size]

        chunks.append(Chunk(id=doc_id + ":" + str(chunk_id), document_id=doc_id, content=chunk))
        chunk_id += 1 

    print(f"\nCompleted window chunking: {doc_id} with {chunk_id + 1} chunks")

    return chunks