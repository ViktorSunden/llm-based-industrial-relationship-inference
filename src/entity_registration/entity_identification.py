

from src.types.entity import Entity, Attribute
from src.types.preprocessing import FlatItemList, FileData

from typing import List, Dict
from collections import defaultdict

def get_parent_path(source_path: str) -> str | None:

    if "." in source_path:
        return source_path.rsplit(".", 1)[0]
    return None


def find_existing_parent_entity(source_path: str, entity_paths: set[str]) -> str | None:

    current = source_path

    while "." in current:
        current = current.rsplit(".", 1)[0]

        if current in entity_paths:
            return current
    
    return None

#------------------------------------
# Main Entity Identification Function
#
# Takes a FileData Object and returns an array of Entities
# An entity is any hierarchical path which has a direct child with a terminal value
# Example:
# motor.power = 200 -> motor is an entity
# Root entities are the entities
#------------------------------------
def identify_entities(file: FileData) -> List[Entity]:

    normalized_data: FlatItemList = file.get_normalized_data()
    document_id = file.document_id
    if not normalized_data:
        return []

    parent_to_children = defaultdict(list)

    for source_path, value in normalized_data:

        parent = get_parent_path(source_path)

        if parent is not None:
            parent_to_children[parent].append((source_path, value))

    entities: Dict[str, Entity] = {}



    # sort ensures parent-first stability
    for parent_path, children in sorted(
        parent_to_children.items(),
        key=lambda x: x[0].count(".")
    ):

        entity_id = Entity.create_entity_id(
            parent_path
        )

        attributes = [
            Attribute(
                name=child[len(parent_path)+1:],
                value=value
            )
            for child, value in children
        ]

        entity = Entity(
            entity_id=entity_id,
            document_id=document_id,

            root_entity_id=entity_id,
            parent_entity_id=None,

            attributes=attributes
        )

        entities[parent_path] = entity

    entity_path_set = set(entities.keys())

    # resolve hierarchy
    for path, entity in entities.items():

        parent_path = find_existing_parent_entity(path, entity_path_set)

        if parent_path in entities:

            parent = entities[parent_path]

            entity.parent_entity_id = parent.entity_id
            entity.root_entity_id = parent.root_entity_id

    return list(entities.values())