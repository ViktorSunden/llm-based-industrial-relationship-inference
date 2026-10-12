
from typing import List, Tuple

from src.types.chunking import Chunk
from src.types.entity import EntityRegistry, Entity


def entityChunking(input: EntityRegistry, chunk_size: int = 15) -> List[Chunk]:

    registry: EntityRegistry = input

    root_ids: List[str] = registry.get_root_entity_ids()
    document_id = registry.get_document_id()

    chunks: List[Chunk] = []
    current_chunk_id = 0

    print(f"\nStarting entity chunking: {document_id} with root entity IDs: {root_ids}")

    for rid in root_ids:

        entity_list: List[Entity] = registry.get_entities_by_root_id(rid)
        sorted_entity_list: List[Entity] = sorted(entity_list, key=lambda e: e.entity_id)

        print(f"\nProcessing root entity ID: {rid} with {len(sorted_entity_list)} entities")

        entity_chunks, current_chunk_id = greedy_entity_chunking(sorted_entity_list, document_id=document_id, chunk_size=chunk_size, chunk_id=current_chunk_id)

        chunks.extend(entity_chunks)

    print(f"\nCompleted entity chunking: {document_id} with {current_chunk_id + 1} chunks")

    return chunks


def create_entity_content(entity: Entity) -> Tuple[int, str]:

    content = f"Entity ID: {entity.entity_id}\n"
    content += "Attributes:\n"
    for attr in entity.attributes:
        content += f"- {attr.name}: {attr.value}\n"
    content += "\n"

    content_length = len(entity.attributes)

    return content_length, content

def greedy_entity_chunking(entities: List[Entity], document_id: str, chunk_size: int = 15, chunk_id: int = 0) -> Tuple[List[Chunk], int]:

    entity_content = (
        (entity, *create_entity_content(entity))
        for entity in entities
    )

    chunk_content = ""
    chunk_list: List[Chunk] = []
    current_entity_ids: List[str] = []
    current_chunk_size = 0

    for (entity, content_length, content) in entity_content:

        if current_chunk_size + content_length > chunk_size and chunk_content:
            # Start a new chunk
            chunk_list.append(Chunk(f"{document_id}:{chunk_id}", document_id=document_id, content=chunk_content, entity_ids=current_entity_ids))
            chunk_id += 1
            current_entity_ids = []
            chunk_content = ""
            current_chunk_size = 0

        current_entity_ids.append(entity.entity_id)
        chunk_content += content
        current_chunk_size += content_length

    if chunk_content:
        chunk_list.append(Chunk(f"{document_id}:{chunk_id}", document_id=document_id, content=chunk_content, entity_ids=current_entity_ids))
        chunk_id += 1

    return chunk_list, chunk_id