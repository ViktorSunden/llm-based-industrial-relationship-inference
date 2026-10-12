
from src.types.preprocessing import FlatItemList
from dataclasses import dataclass, field
from typing import Dict, List, Tuple



@dataclass
class Chunk:
    id: str
    document_id: str
    content: FlatItemList | str
    entity_ids: list[str] = field(default_factory=list)

ChunkDict = Dict[str, List[Chunk]]

@dataclass
class ChunkPair:
    left: Chunk
    right: Chunk

ChunkPairDict = Dict[Tuple[str, str], List[ChunkPair]]
