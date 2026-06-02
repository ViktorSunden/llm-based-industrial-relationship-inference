
from src.types.preprocessing import FlatItemList

from dataclasses import dataclass
from typing import List



@dataclass
class Chunk:
    id: str
    document_id: str
    content: FlatItemList


@dataclass
class ChunkedItemList:

    document_id: str
    chunks: List[Chunk]

@dataclass
class EntityChunk:
    chunk_id: str
    document_id: str
    content: str

@dataclass
class EntityChunkedList:

    document_id: str
    chunks: List[EntityChunk]


@dataclass
class ChunkPair:
    chunk1: Chunk
    chunk2: Chunk

@dataclass
class EntityChunkPair:
    chunk1: EntityChunk
    chunk2: EntityChunk
