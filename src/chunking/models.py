
from dataclasses import dataclass
from typing import List
from src.types.preprocessing import FlatItemList


@dataclass
class Chunk:
    id: int
    content: FlatItemList


@dataclass
class ChunkedItemList:

    document_id: str
    chunks: List[Chunk]

@dataclass
class EntityChunk:
    chunk_id: int
    content: str

@dataclass
class EntityChunkedList:

    document_id: str
    chunks: List[EntityChunk]