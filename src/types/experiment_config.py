


from dataclasses import dataclass
from pathlib import Path
from enum import Enum

class ChunkingMethod(Enum):
    FULLWINDOW = "fullwindow"
    WINDOW = "window"
    ENTITY = "entity"
    FULLROOTENTITY = "fullrootentity"


@dataclass
class ExperimentConfig:
    chunking_strategy: ChunkingMethod
    chunk_size: int | None
    similarity_matching: bool
    similarity_threshold: float
    embedding_model: str | None
    ground_truth_path: Path
    predicate_set_path: Path
