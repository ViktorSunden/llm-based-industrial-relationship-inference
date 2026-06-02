
from src.types.chunking import ChunkPair, EntityChunkPair

from dataclasses import dataclass

@dataclass
class Prompt:
    chunkpair: ChunkPair | EntityChunkPair
    payload: str


@dataclass
class Response:
    chunk1_doc_id: str
    chunk2_doc_id: str

    response: str

