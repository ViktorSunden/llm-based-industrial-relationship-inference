from pathlib import Path
from typing import List

from src.utils.ground_truth_generation.generator import GroundTruthGenerator
from src.entity_registration import extract_registry_json
from src.types.entity import EntityRegistry
from src.knowledge_graph import KnowledgeGraph

# ----------------------------------------------------------
# Function to load entity registries from input files or directory
# ----------------------------------------------------------
def load_registries(
    input_dir: str | None = None,
    input_files: List[str] | None = None,
) -> List[EntityRegistry]:

    source_files: List[Path] = []

    if input_dir:
        directory = Path(input_dir)

        if not directory.is_dir():
            raise NotADirectoryError(
                f"Input directory does not exist: {directory}"
            )

        source_files.extend(
            path
            for path in directory.iterdir()
            if path.is_file()
            and path.suffix.lower() in {".json", ".xml"}
        )

    if input_files:
        source_files.extend(Path(path) for path in input_files)

    # Remove duplicates while preserving order.
    source_files = list(
        dict.fromkeys(path.resolve() for path in source_files)
    )

    if not source_files:
        raise ValueError("No input files provided or found.")

    registries: List[EntityRegistry] = []

    for source_path in source_files:
        if not source_path.is_file():
            raise FileNotFoundError(
                f"Input document does not exist: {source_path}"
            )

        registry = extract_registry_json(source_path.name)

        if registry is None:
            raise RuntimeError(
                f"Failed to load entity registry for '{source_path}'. "
                "Check that its registry exists and is valid."
            )

        registries.append(registry)

    return registries

# ----------------------------------------------------------
# Generate Ground Truth Knowledge Graph
#
# Generates ground-truth relationships from a JSON file and
# converts them into a knowledge graph using entity registries
# and a predicate set from a JSON file.
#
# The resulting knowledge graph is serialized as a TTL file
# in the same directory as the input ground truth JSON file.
# ----------------------------------------------------------
def generate_ground_truth(
    file_path: str,
    predicate_path: str,
    input_dir: str | None = None,
    input_files: List[str] | None = None,
) -> None:

    if not Path(file_path).is_file():
        raise FileNotFoundError(
            f"Ground-truth JSON file does not exist: {file_path}"
        )

    if not Path(predicate_path).is_file():
        raise FileNotFoundError(
            f"Predicate configuration does not exist: {predicate_path}"
        )

    registries = load_registries(
        input_dir=input_dir,
        input_files=input_files,
    )

    generator = GroundTruthGenerator(
        file_path=file_path,
        registries=registries,
        predicate_set_path=predicate_path,
    )

    relationships = generator.process_file()

    output_path = Path(file_path).with_suffix(".ttl")

    gt_graph = KnowledgeGraph("ground_truth")
    gt_graph.add_relationships(relationships)
    gt_graph.serialize(str(output_path))

    print(
        f"Generated {len(relationships)} ground-truth relationships "
        f"using {len(registries)} entity registries."
    )
    print(f"Knowledge graph saved to: {output_path}")