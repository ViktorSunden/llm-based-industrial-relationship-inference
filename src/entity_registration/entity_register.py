
from src.entity_registration.models import EntityRegistry, Entity, Attribute
from src.entity_registration.entity_identification import identify_entities
from src.preprocessing.models import FileData
from typing import List
import json
from pathlib import Path

def create_entity_registry(file: FileData) -> EntityRegistry:

    normalized_data = file.get_normalized_data()

    document_id = file.id_hash

    if not document_id:
        raise ValueError("File has no document id")

    if not normalized_data:
        raise ValueError("File has no normalized data")

    registry = EntityRegistry(
        document_id=file.id_hash
    )

    entities: List[Entity] = identify_entities(file)

    registry.add_entities(entities)

    return registry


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
                "source_path": e.source_path,
                "root_path": e.root_path,
                "relative_path": e.relative_path,
                "attributes": [
                    {"name": a.name, "value": a.value}
                    for a in e.attributes
                ]
            }
            for e in entities
        ],
        "entity_index": {
            e.source_path: e.entity_id for e in entities
        }        
    }

def save_registry_json(registry: EntityRegistry):

    doc_id = registry.get_document_id()
    payload = serialize_entities(registry)

    path = Path("data") / f"{doc_id}.json"

    try:

        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
    
    except FileExistsError:
        print(f"File {path} already exists")

    except Exception as e:
        print(f"Unknown error when trying to write to file: {path}: {e}")

def extract_registry_json(document_id: str) -> EntityRegistry | None:

    path = Path("data") / f"{document_id}.json"

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            print(f"Successfully loaded JSON file: {path}")
        
        if data["document_id"] != document_id:
            raise ValueError(f"Document id mismatch")
        
        register = EntityRegistry(
            document_id=document_id
        )

        for e in data["entities"]:

            attributes: List[Attribute] = [
                Attribute(
                    attribute["name"],
                    attribute["value"]
                )
                for attribute in e["attributes"]
            ]

            entity = Entity(
                entity_id=e["entity_id"],
                document_id=document_id,
                root_entity_id=e["root_entity_id"],
                parent_entity_id=e["parent_entity_id"],
                source_path=e["source_path"],
                root_path=e["root_path"],
                relative_path=e["relative_path"],
                attributes=attributes
            )
            
            register.add_entity(entity)

        print(f"Successfully retrieved register from file: {document_id}")
        return register

    
    except FileNotFoundError:
        print("File does not exist, new entity registration required")
        return None
    
    except Exception as e:
        print(f"Unknown error occured file trying to read from file: {path} : {e}")
        return None

    
