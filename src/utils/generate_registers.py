
from typing import List
from pathlib import Path

from src.preprocessing.parser import load_documents
from src.entity_registration import create_entity_registries, save_registry_json
from src.types.entity import EntityRegistry

# ----------------------------------------------------------
# Function to create the data and registry directory
# ----------------------------------------------------------
def create_data_registry_dir():

    registry_path = Path("data/registries")

    registry_path.mkdir(parents=True, exist_ok=True)


# ----------------------------------------------------------
# Function to generate entity registries from input files or directory
# ----------------------------------------------------------
def generate_entity_registries(
    input_dir: str | None = None,
    input_files: List[str] | None = None,
) -> List[EntityRegistry]:

    documents = load_documents(
        input_files=input_files,
        input_dir=input_dir,
    )

    create_data_registry_dir()

    registries: List[EntityRegistry] = create_entity_registries(documents)

    for registry in registries:
        save_registry_json(registry)

    if not registries:
        raise ValueError("No entity registries were generated.")

    return registries