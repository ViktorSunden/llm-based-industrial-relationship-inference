
from src.experiment_pipeline import ExperimentPipeline

from src.utils.experiment_logger import Tee
from src.utils.ground_truth_generation import generate_ground_truth
from src.utils import load_predicate_set, load_experiment_config, generate_entity_registries

from src.types.experiment_config import ExperimentConfig

from src.types.predicates import PredicateSet

import sys
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path
import argparse

# ----------------------------------------------------------
# Main Entry Point
#
# Provides the command-line interface for the experiment pipeline, allowing users to run experiments, generate entity registries, or create ground-truth knowledge graphs.
#
# Supported operations:
# - Run relationship inference experiments
# - Generate entity registries from source documents
# - Generate ground-truth knowledge graphs
#
# Experiment runs are assigned separate output directories,
# with terminal output recorded in a log file.
# ----------------------------------------------------------

def create_run_directory(run_no: int) -> Path:
    run_dir = Path("results") / f"run_{run_no:03d}"

    subdirectories = [
        "chunks",
        "candidate_pairs",
        "llm_responses",
        "relationships",
        "knowledge_graphs",
        "evaluation_results",
        "removed_triples"
    ]

    for directory in subdirectories:
        (run_dir / directory).mkdir(parents=True, exist_ok=True)

    return run_dir

def main(args):
    input_files = args.input_files
    input_dir = args.input_dir
    config: ExperimentConfig = load_experiment_config(args.config_file)

    predicate_set: PredicateSet = load_predicate_set(config.predicate_set_path)

    run_dir = create_run_directory(args.run_no)

    pipeline = ExperimentPipeline(
        config=config,
        run_dir=run_dir,
        predicate_set=predicate_set,
        input_dir=input_dir,
        input_files=input_files,
    )

    terminal_log = run_dir / "terminal.log"

    with terminal_log.open("w", encoding="utf-8") as log_file:
        stdout_tee = Tee(sys.stdout, log_file)
        stderr_tee = Tee(sys.stderr, log_file)

        with redirect_stdout(stdout_tee), redirect_stderr(stderr_tee):
            pipeline.run()



if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        prog="python -m src.main",
        description=(
            "Provenance Graph AI: infer relationships between entities "
            "from heterogeneous industrial data sources and generate "
            "entity registries or ground-truth knowledge graphs."
        ),
        epilog=(
            "Examples:\n"
            "  Run an experiment:\n"
            "    python -m src.main experiment --input_dir data/documents "
            "--config_file config/experiment.json --run_no 1\n\n"
            "  Generate entity registries:\n"
            "    python -m src.main entity_registry_generation "
            "--input_dir data/documents\n\n"
            "  Generate registries for specific files:\n"
            "    python -m src.main entity_registry_generation "
            "--input_files data/documents/motor_a.json "
            "data/documents/motor_b.json\n\n"
            "  Generate ground truth:\n"
            "    python -m src.main ground_truth_generation "
            "--file_path data/ground_truth/ground_truth.json "
            "--input_dir data/documents "
            "--predicate_path data/predicate_set/predicateV1.json"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    subparsers = parser.add_subparsers(
        dest="command",
        required=True,
        title="commands",
        description="Choose the operation to execute.",
    )

    def add_input_arguments(command_parser):
        input_group = command_parser.add_argument_group("Input documents")

        input_group.add_argument(
            "--input_dir",
            type=str,
            metavar="DIRECTORY",
            help=(
                "Directory containing source documents. Use this or "
                "--input_files; at least one is required."
            ),
        )
        input_group.add_argument(
            "--input_files",
            nargs="+",
            metavar="FILE",
            help=(
                "One or more source document paths. Use this or "
                "--input_dir; at least one is required."
            ),
        )

    # Experiment command
    experiment_parser = subparsers.add_parser(
        "experiment",
        help="Run the relationship inference experiment.",
        description="""Run the LLM-based relationship inference pipeline
and evaluate its results.

Required experiment configuration JSON structure:
{
  "chunking_strategy": "full",
  "chunk_size": 10,
  "similarity_matching": false,
  "similarity_threshold": 0.7,
  "ground_truth_path": "data/ground_truth/ground_truth.ttl",
  "predicate_set_path": "data/predicate_set/predicateV1.json"
}

Supported chunking strategies: full, window, entity.

Example predicate set JSON structure:
{
  "predicates": [
    {
      "name": "same_as",
      "symmetric": true
    }
  ]
}""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    add_input_arguments(experiment_parser)

    experiment_group = experiment_parser.add_argument_group(
        "Experiment options"
    )
    experiment_group.add_argument(
        "--config_file",
        type=str,
        required=True,
        metavar="JSON_FILE",
        help="Path to the experiment configuration JSON file (see above).",
    )
    experiment_group.add_argument(
        "--run_no",
        type=int,
        required=True,
        metavar="NUMBER",
        help="Experiment run number, e.g. 1, 2, or 3.",
    )

        # Ground-truth generation command
    ground_truth_parser = subparsers.add_parser(
        "ground_truth_generation",
        help="Verify constructed JSON ground truth and construct knowledge graph representation",
        description="""Generate ground-truth relationships from the input ground-truth document and verify them with the input document registers and configured predicate set.

Predicate set JSON structure:
{
  "predicates": [
    {
      "name": "same_as",
      "symmetric": true
    }
  ]
}

Ground-truth JSON file structure, construct these files using generated entity registers:
{
  "ground_truth_relationships": [
    {
      "subject_entity": "assetAdministrationShell",
      "predicate": "same_as",
      "object_entity": "assetAdministrationShell.asset",
      "subject_document": "motor_a.json",
      "object_document": "motor_b.json",
      "provenance": [
        {
          "subject_source_entity": "assetAdministrationShell",
          "object_source_entity": "assetAdministrationShell.asset"
        }
      ]
    }
  ]
}

The ground-truth JSON contains a list of expected relationships.
Each relationship identifies the subject and object entities,
their source documents, the predicate, and provenance information.""",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    add_input_arguments(ground_truth_parser)

    ground_truth_group = ground_truth_parser.add_argument_group(
        "Ground-truth generation options"
    )
    ground_truth_group.add_argument(
        "--file_path",
        type=str,
        required=True,
        metavar="JSON_FILE",
        help="Input JSON file for ground truth generation. For correct structure see above",
    )
    ground_truth_group.add_argument(
        "--predicate_path",
        type=str,
        required=True,
        metavar="JSON_FILE",
        help="Path to the predicate-set JSON file.",
    )


    # Entity registry generation command
    registry_parser = subparsers.add_parser(
        "entity_registry_generation",
        help="Generate entity registries for source documents.",
        description=(
            "Create entity registries for the supplied JSON/XML documents "
            "and save them for later processing."
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    add_input_arguments(registry_parser)

    args = parser.parse_args()

    # Validate shared input arguments
    if not args.input_dir and not args.input_files:
        parser.error(
            f"{args.command} requires either --input_dir or --input_files"
        )

    # Dispatch to the selected command
    if args.command == "experiment":
        main(args)

    elif args.command == "ground_truth_generation":
        generate_ground_truth(
            file_path=args.file_path,
            predicate_path=args.predicate_path,
            input_dir=args.input_dir,
            input_files=args.input_files,
        )

    elif args.command == "entity_registry_generation":
        generate_entity_registries(
            input_dir=args.input_dir,
            input_files=args.input_files,
        )
