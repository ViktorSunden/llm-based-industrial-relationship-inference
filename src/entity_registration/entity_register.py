
from src.entity_registration.models import EntityRegisteration, Entity
from src.entity_registration.entity_identification import identify_entities
from src.preprocessing.models import FileData
from src.types.preprocessing import FlatItemList
import json
from typing import Dict

def create_entity_registration(file: FileData) -> EntityRegisteration:

    normalized_data = file.get_normalized_data()

    document_id = file.id_hash

    if not document_id:
        raise ValueError("File has no document id")

    if not normalized_data:
        raise ValueError("File has no normalized data")

    registry = EntityRegisteration(
        document_id=file.id_hash
    )

    entities = identify_entities(file)

    registry.add_entities(entities)

    return registry


def store_entity_registration(entity_registration: EntityRegisteration, file_path: str) -> None:
    
    with open(file_path, "w") as f:
        json.dump(entity_registration.__dict__, f, indent=4)


def load_entity_registration(file_path: str) -> EntityRegisteration:
    
    with open(file_path, "r") as f:
        data = json.load(f)
    
    return EntityRegisteration(**data)  
    
