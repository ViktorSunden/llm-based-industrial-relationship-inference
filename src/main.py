

from src.chunking.window_chunking import windowChunking
from src.chunking.entity_chunking import entityChunking

from src.preprocessing.parser import load_json_file, load_xml_file
from src.preprocessing import preprocess_text

from src.entity_registration.entity_register import create_entity_registry, save_registry_json, extract_registry_json

from src.llm.prompt.window_prompt import create_window_prompt
from src.llm.handler import llm_handler

from src.types.entity import Entity, EntityRegistry
from src.types.preprocessing import FileData
from src.types.chunking import Chunk, ChunkedItemList, EntityChunk, EntityChunkedList, ChunkPair
from src.types.llm import Prompt, Response

from typing import List
from pathlib import Path
import argparse


def collect_files(input_files=None, input_dir=None):
    files = []

    if input_files:
        files.extend(Path(f) for f in input_files)

    if input_dir:
        files.extend(Path(input_dir).glob("*"))

    files = [
        f for f in files
        if f.is_file() and f.suffix in ['.json', '.xml']
    ]

    print(f"\nCollected files: {files}")

    return files


def process_file(file_path: Path) -> FileData:

    data = None
    
    if file_path.suffix == '.json':
        data = load_json_file(file_path)

    elif file_path.suffix == '.xml':
        data = load_xml_file(file_path)

    if data is None:
        print(f"Skipping file due to loading error: {file_path}")
        return None

    file_data = FileData(file_path, data)

    preprocess_text(file_data)
    
    return file_data

def create_chunkpairs(
        chunks1: ChunkedItemList,
        chunks2: ChunkedItemList
) -> List[ChunkPair]:
    
    return [
        ChunkPair(chunk1=c1, chunk2=c2)
        for c1 in chunks1.chunks
        for c2 in chunks2.chunks
    ]

def main(args):

    if not args.input and not args.input_dir:
        print("Error: Please provide at least one input file or an input directory.")
        return
    

    files = collect_files(args.input, args.input_dir)

    processed_files: List[FileData] = [
        process_file(file_path) for file_path in files
    ]

    chunk_doc1: ChunkedItemList = windowChunking(processed_files[0])
    chunk_doc2: ChunkedItemList = windowChunking(processed_files[1])

    chunkpairs:List[ChunkPair] = create_chunkpairs(chunks1=chunk_doc1, chunks2=chunk_doc2)

    responses: List[Response] = llm_handler(chunkpairs)

    for idx,response in enumerate(responses):
        print(f"Response {idx}:")
        print(response)
        print("")

    """

    entity_registers: List[EntityRegistry] = [
        extract_registry_json(f.id_hash)
        for f in processed_files
    ]

    if not entity_registers:
        print("No entity registers found. Exiting.")
        return
    
    chunked_entities: List[EntityChunkedList] = []

    chunk_size = 25
    
    for register in entity_registers:
        if register is None:
            continue

        chunked_entities.append(entityChunking(register, chunk_size=chunk_size))
    
    
    for document_chunks in chunked_entities:
        print(f"\nChunks with size bound {chunk_size} for Document ID: {document_chunks.document_id}")
        for chunk in document_chunks.chunks:
            print(f"Chunk ID: {chunk.chunk_id}")
            for line in chunk.content.splitlines():
                print(f"  {line}")
    """
    


    """

    entity_registers = []

    # --- Build registries ---
    for file in processed_files:

        register = create_entity_registry(file)
        entity_registers.append(register)

    
    # --- Print results ---
    for register in entity_registers:

        if register is None:
            continue

        print("\n" + "=" * 80)
        print(f"Register for document_id: {register.document_id}")
        print("=" * 80)

        print("\nEntities:")
        for entity_id, entity in register.entities.items():
            print(f"- {entity_id}")
            print(f"  root: {entity.root_entity_id}")
            print(f"  parent: {entity.parent_entity_id}")
            print(f"  attributes: {[ (a.name, a.value) for a in entity.attributes ]}")
            print()

        print("\nRoot Entities:")
        for doc_id, roots in register.root_entities.items():
            print(f"- {doc_id}: {roots}")

        print("\nDocument Entity Index:")
        for doc_id, entities in register.document_entity_by_index.items():
            print(f"- {doc_id}: {len(entities)} entities")

        save_registry_json(register)
        """
    


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Provenance Graph AI - JSON Preprocessing")

    parser.add_argument(
        '--input',
        nargs='+',
        help='One or more input file paths (JSON or XML)'
    )

    parser.add_argument(
        '--input_dir',
        type=str,
        help='Directories containing input files (JSON or XML)'
    )

    args = parser.parse_args()

    main(args)