
from typing import List
from src.chunking import entityChunking, windowChunking
from src.types import FileData, EntityRegistry, ChunkingMethod, ChunkDict

# ----------------------------------------------------------
# Handler for entity chunking
# ----------------------------------------------------------
def create_chunks(registers: List[EntityRegistry], input_files: List[FileData], chunking_strategy: ChunkingMethod, chunk_size: int | None) -> ChunkDict:

    chunks: ChunkDict = {}

    if chunking_strategy in (ChunkingMethod.WINDOW, ChunkingMethod.ENTITY) and chunk_size is None:
        raise ValueError(
            "Chunk size is required for window and entity chunking"
        )

    if chunking_strategy == ChunkingMethod.FULL:
        for file in input_files:
            chunks[file.document_id] = windowChunking(file, chunk_size, True)
        return chunks

    elif chunking_strategy == ChunkingMethod.WINDOW:
        for file in input_files:
            chunks[file.document_id] = windowChunking(file, chunk_size, False)
        return chunks

    elif chunking_strategy == ChunkingMethod.ENTITY:
        for register in registers:
            chunks[register.get_document_id()] = entityChunking(register, chunk_size)
        return chunks

    else:
        raise ValueError(
            f"Unsupported chunking strategy: {chunking_strategy}"
        )