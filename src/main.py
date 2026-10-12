
from src.preprocessing import load_json_file

from src.experiment_pipeline import ExperimentPipeline

from src.types import ExperimentConfig, ChunkingMethod, predicateV1


from pathlib import Path
import argparse


def create_run_directory(run_no: int) -> Path:
    run_dir = Path("results") / f"run_{run_no:03d}"

    subdirectories = [
        "chunks",
        "candidate_pairs",
        "llm_responses",
        "relationships",
        "knowledge_graph",
        "evaluation",
    ]

    for directory in subdirectories:
        (run_dir / directory).mkdir(parents=True, exist_ok=True)

    return run_dir


def load_experiment_config(config) -> ExperimentConfig:

    data = load_json_file(config)

    chunking_strategy = data["chunking_strategy"]

    if chunking_strategy == "full":
        chunking_strategy = ChunkingMethod.FULL

    elif chunking_strategy == "window":
            chunking_strategy = ChunkingMethod.WINDOW

    elif chunking_strategy == "entity":
            chunking_strategy = ChunkingMethod.ENTITY

    else:
         raise ValueError(
              f"Unsupported chunking_strategy: {chunking_strategy} in config file"
         )

    

    return(ExperimentConfig(
        chunking_strategy,
        data["chunk_size"],
        data["similarity_matching"],
        data["similarity_threshold"],
        Path(data["ground_truth_path"])
    ))

def main(args):

    input_files = args.input
    input_dir = args.input_dir
    config: ExperimentConfig = load_experiment_config(args.config_file)

    run_dir = create_run_directory(args.run_no)

    pipeline = ExperimentPipeline(
        config=config,
        run_dir=run_dir,
        input_dir=input_dir,
        input_files=input_files
        
    )

    pipeline.run()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Provenance Graph AI - Relationship Inference Experiment"
    )

    parser.add_argument(
        "--input",
        nargs="+",
        help="One or more input file paths (JSON or XML)"
    )

    parser.add_argument(
        "--input_dir",
        type=str,
        help="Directory containing input files (JSON or XML)"
    )

    parser.add_argument(
        "--config_file",
        type=str,
        required=True,
        help="Experiment configuration file"
    )

    parser.add_argument(
        "--run_no",
        type=int,
        required=True,
        help="Experiment run number"
    )

    args = parser.parse_args()

    main(args)