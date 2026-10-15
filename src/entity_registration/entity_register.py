

from src.entity_registration.entity_identification import identify_entities

from src.types.preprocessing import FileData
from src.types.entity import EntityRegistry, Entity, Attribute

from typing import List
import json
from pathlib import Path

# ----------------------------------------------------------
# Creates entity registries from several files
# ----------------------------------------------------------
def create_entity_registries(files: List[FileData]) -> List[EntityRegistry]:

    registries: List[EntityRegistry] = []

    print("\nCreating entity registers...")

    for file in files:
        registry = create_entity_registry(file)
        print(f"\nCreated entity registry for document: {registry.document_id}")
        save_registry_json(registry)
        print(f"Saved registry to: data/registries/{registry.get_document_name()}_{registry.get_document_type()}_entity_registry.json")
        registries.append(registry)

    return registries


def create_entity_registry(file: FileData) -> EntityRegistry:

    normalized_data = file.get_normalized_data()

    document_id = file.document_id

    if not document_id:
        raise ValueError("File has no document id")

    if not normalized_data:
        raise ValueError("File has no normalized data")

    registry = EntityRegistry(
        document_id=document_id
    )

    entities: List[Entity] = identify_entities(file)

    registry.add_entities(entities)

    return registry

# ----------------------------------------------------------
# Serializes entity registries into json format
# ----------------------------------------------------------
def serialize_entities(registry: EntityRegistry) -> dict:

    doc_id = registry.get_document_id()
    entities: List[Entity] = registry.get_entities()

    return {
        "document_id": doc_id,
        "entities": [
            {
                "entity_id": e.entity_id,
                "root_entity_id": e.root_entity_id,
                "parent_entity_id": e.parent_entity_id,
                "attributes": [
                    {"name": a.name, "value": a.value}
                    for a in e.attributes
                ]
            }
            for e in entities
        ],     
    }

# ----------------------------------------------------------
# Saving entity registry in JSON file, in directory data/registries
# ----------------------------------------------------------
def save_registry_json(registry: EntityRegistry):

    document_name = registry.get_document_name()
    document_type = registry.get_document_type()
    payload = serialize_entities(registry)

    path = Path("data/registries") / f"{document_name}_{document_type}_entity_registry.json"

    try:

        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
    
    except FileExistsError:
        print(f"File {path} already exists")

    except Exception as e:
        print(f"Unknown error when trying to write to file: {path}: {e}")

# ----------------------------------------------------------
# Extracy entity registry from JSON file, using a document name from which the entity was derived
# ----------------------------------------------------------
def extract_registry_json(document_id: str) -> EntityRegistry:
    
    document_path = Path(document_id)

    registry_path = (
        Path("data/registries")
        / f"{document_path.stem}_{document_path.suffix}_entity_registry.json"
    )

    try:
        with open(registry_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        if data.get("document_id") != document_id:
            raise ValueError(
                f"Document ID mismatch in registry '{registry_path}': "
                f"expected '{document_id}', got '{data.get('document_id')}'"
            )

        register = EntityRegistry(document_id=document_id)

        for e in data["entities"]:
            attributes = [
                Attribute(attribute["name"], attribute["value"])
                for attribute in e["attributes"]
            ]

            register.add_entity(
                Entity(
                    entity_id=e["entity_id"],
                    document_id=document_id,
                    root_entity_id=e["root_entity_id"],
                    parent_entity_id=e["parent_entity_id"],
                    attributes=attributes,
                )
            )

        return register

    except FileNotFoundError as exc:
        raise FileNotFoundError(
            f"Entity registry not found: '{registry_path}'. "
            "Run entity registration before generating ground truth."
        ) from exc

    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise ValueError(
            f"Invalid entity registry file '{registry_path}': {exc}"
        ) from exc
