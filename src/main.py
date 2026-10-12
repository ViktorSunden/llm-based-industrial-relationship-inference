
from src.chunking.window_chunking import windowChunking
from src.chunking.entity_chunking import entityChunking

from src.preprocessing import load_documents, load_json_file

from src.entity_registration.entity_register import create_entity_registry, save_registry_json, extract_registry_json

from src.candidate_pairing.similarity_matcher import SimilarityMatcher, format_chunk

from src.llm.prompt import create_window_prompt, create_entity_prompt
from src.llm import handler

from src.relationship_postprocessing import response_to_entities_handler, RelationshipPostProcessor

from src.knowledge_graph import KnowledgeGraph, get_ground_truth_matches, get_inferrence_matches

from src.ground_truth import GroundTruthGenerator

from src.types import ExperimentConfig, ChunkingMethod, predicateV1

from src.types.entity import Entity, EntityRegistry
from src.types.preprocessing import FileData
from src.types.chunking import Chunk, ChunkPair
from src.types.llm import Response
from src.types.postprocessing import SourceLevelRelationship
from src.types.relationship import Relationship

from itertools import combinations
from typing import List, Dict
from pathlib import Path
from rdflib import Graph
import argparse
import json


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

    return(ExperimentConfig(
        data["segmentation_strategy"],
        data["chunk_size"],
        data["similarity_matching"],
        data["similarity_threshold"]
    ))

def main(args):

    config: ExperimentConfig = load_experiment_config(args.config_file)

    run_dir = create_run_directory(args.run_no)

    pipeline = ExperimentPipeline(
        config=config,
        run_dir=run_dir,
        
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