from src.types.experiment_config import ExperimentConfig, ChunkingMethod
from src.utils.json_parser import load_json_file
from pathlib import Path

# ----------------------------------------------------------
# Function to load experiment configuration from a JSON file
# ----------------------------------------------------------

def load_experiment_config(config) -> ExperimentConfig:

    data = load_json_file(config)

    chunking_strategy = data["chunking_strategy"]

    embedding_model = data["embedding_model"]

    if chunking_strategy == "fullwindow":
        chunking_strategy = ChunkingMethod.FULLWINDOW

    elif chunking_strategy == "window":
            chunking_strategy = ChunkingMethod.WINDOW

    elif chunking_strategy == "entity":
            chunking_strategy = ChunkingMethod.ENTITY

    elif chunking_strategy == "fullrootentity":
            chunking_strategy = ChunkingMethod.FULLROOTENTITY

    else:
         raise ValueError(
              f"Unsupported chunking_strategy: {chunking_strategy} in config file"
         )

    #set default
    if embedding_model is None:
          embedding_model = "sentence-transformers/all-mpnet-base-v2"
    
    

    return(ExperimentConfig(
        chunking_strategy,
        data["chunk_size"],
        data["similarity_matching"],
        data["similarity_threshold"],
        embedding_model,
        Path(data["ground_truth_path"]),
        Path(data["predicate_set_path"])
    ))
