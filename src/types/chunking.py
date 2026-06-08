
from src.types.preprocessing import FlatItemList

from dataclasses import dataclass



@dataclass
class Chunk:
    id: str
    document_id: str
    content: FlatItemList | str


@dataclass
class ChunkPair:
    left: Chunk
    right: Chunk

