

from src.types.entity import Entity, Attribute
from src.types.preprocessing import FlatItemList, FileData

from typing import List, Dict
from collections import defaultdict

# Returns the closest hierarchical parent path from a hierarcichal path by spliting the last dot, else None
def get_parent_path(source_path: str) -> str | None:

    if "." in source_path:
        return source_path.rsplit(".", 1)[0]
    return None

# Checks if the source path has a valid parent entity, else None
def find_existing_parent_entity(source_path: str, entity_paths: set[str]) -> str | None:

    current = source_path

    while "." in current:
        current = current.rsplit(".", 1)[0]

        if current in entity_paths:
            return current
    
    return None


# Entity Identification
# Converts normalized path/value pairs into entities based on their
# hierarchical structure.
#
# First, groups each path/value pair under its immediate parent path.
# Each parent path becomes an entity, with its direct children represented
# as attributes.
#
# Entities are created in hierarchical order, from shallower to deeper
# paths, ensuring a consistent parent-first ordering in the entity registry.
#
# Next, resolves each entity's parent ID by finding the nearest ancestor
# path that corresponds to an existing entity.
#
# Finally, resolves each entity's root ID by traversing its parent links
# until the top-level entity is reached.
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

    # resolve parent ids
    for path, entity in entities.items():
        parent_path = find_existing_parent_entity(path, entity_path_set)

        if parent_path is not None:
            entity.parent_entity_id = entities[parent_path].entity_id

    entities_by_id = {
        entity.entity_id: entity
        for entity in entities.values()
    }

    # resolve root ids
    for entity in entities.values():
        current = entity

        while current.parent_entity_id is not None:
            current = entities_by_id[current.parent_entity_id]

        entity.root_entity_id = current.entity_id

    return list(entities.values())