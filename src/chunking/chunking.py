
from typing import List
from src.chunking import entityChunking, windowChunking
from src.types import FileData, EntityRegistry, ChunkingMethod, ChunkDict

# ----------------------------------------------------------
# Handler for entity chunking
#
# This function takes a list of entity registries and a list of file data objects, along with the specified chunking strategy and chunk size. 
# It creates chunks based on the provided strategy, which can be full window, window, entity, or full root entity chunking.
# ----------------------------------------------------------
def create_chunks(registers: List[EntityRegistry], input_files: List[FileData], chunking_strategy: ChunkingMethod, chunk_size: int | None) -> ChunkDict:

    chunks: ChunkDict = {}

    if chunking_strategy in (ChunkingMethod.WINDOW, ChunkingMethod.ENTITY):
        if chunk_size is None or chunk_size <= 0:
            raise ValueError(
                "A positive chunk size is required for window and entity chunking strategies"
            )

    if chunking_strategy == ChunkingMethod.FULLWINDOW:
        for file in input_files:
            chunks[file.document_id] = windowChunking(file, full_window=True)
        return chunks

    elif chunking_strategy == ChunkingMethod.WINDOW:
        for file in input_files:
            chunks[file.document_id] = windowChunking(file, chunk_size, False)
        return chunks

    elif chunking_strategy == ChunkingMethod.ENTITY:
        for register in registers:
            chunks[register.get_document_id()] = entityChunking(register, chunk_size)
        return chunks

    elif chunking_strategy == ChunkingMethod.FULLROOTENTITY:
        for register in registers:
            chunks[register.get_document_id()] = entityChunking(register, full_root=True)
        return chunks

    else:
        raise ValueError(
            f"Unsupported chunking strategy: {chunking_strategy}"
        )