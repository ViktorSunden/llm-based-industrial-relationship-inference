


from dataclasses import dataclass
from typing import Literal, List

ChunkingMethod = Literal["full", "window", "entity"]

@dataclass
class ExperimentConfig:
    chunking_strategy: ChunkingMethod
    chunk_size: int
    predicate_set: List[str]
    run_no: str