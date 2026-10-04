

from urllib import response

from src.chunking.window_chunking import windowChunking
from src.chunking.entity_chunking import entityChunking

from src.preprocessing.parser import load_json_file, load_xml_file
from src.preprocessing import preprocess_text

from src.entity_registration.entity_register import create_entity_registry, save_registry_json, extract_registry_json

from src.candidate_pairing.similarity_matcher import SimilarityMatcher, format_chunk

from src.llm.prompt import create_window_prompt, create_entity_prompt
from src.llm import handler

from src.relationship_postprocessing import response_to_entities_handler, RelationshipPostProcessor

from src.knowledge_graph import KnowledgeGraph

from src.config import ExperimentConfig, ChunkingMethod, predicateV1

from src.types.entity import Entity, EntityRegistry
from src.types.preprocessing import FileData
from src.types.chunking import Chunk, ChunkPair
from src.types.llm import Response
from src.types.postprocessing import SourceLevelRelationship
from src.types.relationship import Relationship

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
        chunks1: List[Chunk],
        chunks2: List[Chunk]
) -> List[ChunkPair]:
    
    return [
        ChunkPair(left=c1, right=c2)
        for c1 in chunks1
        for c2 in chunks2
    ]

def main(args):

    if not args.input and not args.input_dir:
        print("Error: Please provide at least one input file or an input directory.")
        return
    

    files = collect_files(args.input, args.input_dir)

    processed_files: List[FileData] = [
        process_file(file_path) for file_path in files
    ]

    experiment_config: ExperimentConfig = ExperimentConfig(
        chunking_strategy="entity",
        chunk_size=40,
        predicate_set=predicateV1,
        run_no="1"
    )

    llm_response = {
        "relationships": [
        {
            "subject_chunk": 1,
            "subject_id": "asset",
            "predicate": "same_as",
            "object_chunk": 2,
            "object_id": "EquipmentRecord.Equipment"
        },
        {
            "subject_chunk": 1,
            "subject_id": "asset",
            "predicate": "same_as",
            "object_chunk": 2,
            "object_id": "EquipmentRecord.Equipment.Installation.Area"
        },
        {
            "subject_chunk": 1,
            "subject_id": "asset",
            "predicate": "same_as",
            "object_chunk": 2,
            "object_id": "EquipmentRecord.Equipment.Supplier"
        },
        {
            "subject_chunk": 1,
            "subject_id": "asset.technical_data",
            "predicate": "same_as",
            "object_chunk": 2,
            "object_id": "EquipmentRecord.Equipment.ElectricalSpecification"
        },
        {
            "subject_chunk": 1,
            "subject_id": "asset.sensors[0]",
            "predicate": "same_as",
            "object_chunk": 2,
            "object_id": "EquipmentRecord.Equipment.Instrumentation.Sensor[0]"
        },
        {
            "subject_chunk": 1,
            "subject_id": "asset.sensors[1]",
            "predicate": "same_as",
            "object_chunk": 2,
            "object_id": "EquipmentRecord.Equipment.Instrumentation.Sensor[1]"
        },
        {
            "subject_chunk": 1,
            "subject_id": "asset.maintenance",
            "predicate": "same_as",
            "object_chunk": 2,
            "object_id": "EquipmentRecord.Equipment.ServiceInformation"
        },
        {
            "subject_chunk": 1,
            "subject_id": "asset.sensors[0]",
            "predicate": "same_as",
            "object_chunk": 2,
            "object_id": "EquipmentRecord.Equipment.Instrumentation.Sensor[0].Range"
        },
        {
            "subject_chunk": 1,
            "subject_id": "asset.sensors[1]",
            "predicate": "same_as",
            "object_chunk": 2,
            "object_id": "EquipmentRecord.Equipment.Instrumentation.Sensor[1].Range"
        },
        {
            "subject_chunk": 1,
            "subject_id": "asset.maintenance",
            "predicate": "same_as",
            "object_chunk": 2,
            "object_id": "EquipmentRecord.Equipment.ServiceInformation.MaintenancePeriod"
        }
        ]
    }



    """
    
    chunk_doc1: List[Chunk] = windowChunking(processed_files[0], chunk_size=30)
    chunk_doc2: List[Chunk] = windowChunking(processed_files[1], chunk_size=30)

    possible_pairs = 0

    for j in chunk_doc1:
        for i in chunk_doc2:
            possible_pairs += 1

    similarity_matcher = SimilarityMatcher()

    similar_pairs: List[ChunkPair] = similarity_matcher.select_similar_chunks(
        chunks1=chunk_doc1,
        chunks2=chunk_doc2,
        threshold=0.8
    )

    actual_pairs = len(similar_pairs)

    print(f"\nReduced pairs {actual_pairs}/{possible_pairs}")

    

    responses: List[Response] = llm_handler(similar_pairs, "window")

    for idx,response in enumerate(responses):

        print(f"Response {idx}:")
        print("")
        if not response.response:
            print([])
            continue

        for item in json.loads(response.response)["relationships"]:
            print(f"subject_chunk: {item['subject_chunk']}," 
                  f"subject_id: {item['subject_id']}," 
                  f"predicate: {item['predicate']}, "
                  f"object_chunk: {item['object_chunk']}, "
                  f"object_id: {item['object_id']}")
        print("")

    
    
    
    """
    
    entity_registers: List[EntityRegistry] = [
        extract_registry_json(f.get_file_name(), f.get_file_type(), f.id_hash)
        for f in processed_files
    ]

    if not entity_registers:
        print("No entity registers found.")
        return
    
    entity_registers = []

    # --- Build registries ---
    for file in processed_files:

        register = create_entity_registry(file)
        entity_registers.append(register)

        save_registry_json(register)


    response: List[Response] = []
    
    response.append( Response(
            chunk1_doc_id=entity_registers[0].document_id,
            chunk2_doc_id=entity_registers[1].document_id,
            response=llm_response
        ))

    

    source_entity_relationships: List[SourceLevelRelationship] = response_to_entities_handler(response, entity_registers[0], entity_registers[1])

    relationship_processor = RelationshipPostProcessor(
        source_entity_relationships=source_entity_relationships,
        experiment_config=experiment_config,
        documents=processed_files
    )

    relationships: List[Relationship] = relationship_processor.process()

    """
    for relation in relationships:
        print("")
        print("Relationship:")
        print(f"{relation.subject.entity_id}, {relation.provenance}, {relation.object.entity_id}")
        print("")
        print("Provenance:")
        for prov in relation.provenance:
            print("")
            print(f"Provenance ID: {prov.provenance_id}")
            print(f"Source Entity A: {prov.source_entity_a}") 
            print(f"Source Entity B: {prov.source_entity_b}")
            print(f"Document A: {prov.document_a}")
            print(f"Document B: {prov.document_b}")
            print(f"Chunking Strategy: {prov.chunking_strategy}")
            print(f"Chunk Size: {prov.chunk_size}")
            print(f"Run Number: {prov.run_no}")

    """

    knowledge_graph = KnowledgeGraph()

    knowledge_graph.add_relationships(relationships)

    knowledge_graph.serialize("data/run_1.ttl")

    """
    
    chunks_doc1: List[Chunk] = entityChunking(entity_registers[0], chunk_size=40)
    chunks_doc2: List[Chunk] = entityChunking(entity_registers[1], chunk_size=40)

    possible_pairs = 0

    for j in chunks_doc1:
            for i in chunks_doc2:
                possible_pairs += 1

    similarity_matcher = SimilarityMatcher()

    chunkpairs: List[ChunkPair] = similarity_matcher.select_similar_chunks(
        chunks1=chunks_doc1,
        chunks2=chunks_doc2,
        threshold=0.8
    )

    reduced_pairs = len(chunkpairs)



    print(f"\nReduced pairs {reduced_pairs}/{possible_pairs}")

    
    responses: List[Response] = llm_handler(chunkpairs, "entity")

    for idx,response in enumerate(responses):
    
            print(f"Response {idx}:")
            print("")
            if not response.response:
                print([])
                continue
    
            for item in json.loads(response.response)["relationships"]:
                print(f"subject_chunk: {item['subject_chunk']}," 
                      f"subject_id: {item['subject_id']}," 
                      f"predicate: {item['predicate']}, "
                      f"object_chunk: {item['object_chunk']}, "
                      f"object_id: {item['object_id']}")
            print("")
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