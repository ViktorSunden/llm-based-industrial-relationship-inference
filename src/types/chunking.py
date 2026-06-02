
from src.types.preprocessing import FlatItemList

from dataclasses import dataclass
from typing import List



@dataclass
class Chunk:
    id: str
    document_id: str
    content: FlatItemList | str


@dataclass
class ChunkedItemList:

    document_id: str
    chunks: List[Chunk]


@dataclass
class ChunkPair:
    chunk1: Chunk
    chunk2: Chunk

