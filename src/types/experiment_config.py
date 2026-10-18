


from dataclasses import dataclass
from pathlib import Path
from enum import Enum

class ChunkingMethod(Enum):
    FULL = "full"
    WINDOW = "window"
    ENTITY = "entity"

@dataclass
class ExperimentConfig:
    chunking_strategy: ChunkingMethod
    chunk_size: int | None
    similarity_matching: bool
    similarity_threshold: float
    embedding_model: str | None
    ground_truth_path: Path
    predicate_set_path: Path
