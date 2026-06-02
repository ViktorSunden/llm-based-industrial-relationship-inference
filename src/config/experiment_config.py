


from dataclasses import dataclass
from typing import Literal

ChunkingMethod = Literal["full", "window", "entity"]

@dataclass
class ExperimentConfig:
    chunking_method: ChunkingMethod
    chunk_size: int
    predicate_set: str