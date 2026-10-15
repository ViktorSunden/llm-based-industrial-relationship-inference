
from typing import List

from src.preprocessing.parser import load_documents
from src.entity_registration import create_entity_registries
from src.types.entity import EntityRegistry


def generate_entity_registries(
    input_dir: str | None = None,
    input_files: List[str] | None = None,
) -> List[EntityRegistry]:

    documents = load_documents(
        input_files=input_files,
        input_dir=input_dir,
    )

    registries: List[EntityRegistry] = create_entity_registries(documents)

    if not registries:
        raise ValueError("No entity registries were generated.")

    return registries