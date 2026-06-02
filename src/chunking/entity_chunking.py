
from typing import Dict, List, Tuple

from src.types.chunking import EntityChunk, EntityChunkedList
from src.types.entity import EntityRegistry, Entity


def entityChunking(input: EntityRegistry, chunk_size: int = 15) -> EntityChunkedList:

    registry: EntityRegistry = input

    root_ids: List[str] = registry.get_root_entity_ids()

    document_id = registry.get_document_id()

    document_chunks: EntityChunkedList = EntityChunkedList(document_id=document_id, chunks=[])

    chunks: List[EntityChunk] = []

    current_chunk_id = 0

    print(f"Starting entity chunking for document ID: {document_id} with root entity IDs: {root_ids}\n")

    for rid in root_ids:

        entity_list: List[Entity] = registry.get_entities_by_root_id(rid)

        sorted_entity_list: List[Entity] = sorted(entity_list, key=lambda e: e.entity_id)

        print(f"\nProcessing root entity ID: {rid} with {len(sorted_entity_list)} entities\n")

        print(f"Entities for root ID {rid}:")
        for entity in sorted_entity_list:
            print(f"- Entity ID: {entity.entity_id}")

        entity_chunks, current_chunk_id = greedy_entity_chunking(sorted_entity_list, document_id=document_id, chunk_size=chunk_size, chunk_id=current_chunk_id)

        chunks.extend(entity_chunks)

    print("")

    document_chunks.chunks = chunks

    return document_chunks


def create_entity_content(entity: Entity) -> Tuple[int, str]:

    content = f"Entity ID: {entity.entity_id}\n"
    content += "Attributes:\n"
    for attr in entity.attributes:
        content += f"- {attr.name}: {attr.value}\n"
    content += "\n"

    content_length = content.count("\n")

    return content, content_length

def greedy_entity_chunking(entities: List[Entity], document_id: str, chunk_size: int = 15, chunk_id: int = 0) -> List[EntityChunk]:

    entity_content:Tuple[int, str] = (create_entity_content(entity) for entity in entities)

    chunk_content = ""
    chunk_list: List[EntityChunk] = []

    current_chunk_size = 0

    for (content, content_length) in entity_content:

        if current_chunk_size + content_length > chunk_size:
            # Start a new chunk
            print(f"Creating chunk {chunk_id} with size {current_chunk_size}")
            chunk_list.append(EntityChunk(chunk_id=document_id + ":" + str(chunk_id), document_id=document_id, content=chunk_content))
            chunk_id += 1
            chunk_content = ""
            current_chunk_size = 0


        chunk_content += content
        current_chunk_size += content_length

    if chunk_content:
        print(f"Creating chunk {chunk_id} with size {current_chunk_size}")
        chunk_list.append(EntityChunk(chunk_id=document_id + ":" + str(chunk_id), document_id=document_id, content=chunk_content))
        chunk_id += 1

    chunk_ids: List[str] = [
        chunk.chunk_id
        for chunk in chunk_list
    ]

    print(f"{chunk_ids}")
    

    return chunk_list, chunk_id