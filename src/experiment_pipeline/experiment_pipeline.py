

from src.types.preprocessing import FileData
from src.types.entity import EntityRegistry
from src.types.experiment_config import ExperimentConfig
from src.types.chunking import ChunkDict, ChunkPairDict
from src.types.llm import ResponseDict
from src.types.postprocessing import SourceLevelRelationship
from src.types.relationship import Relationship, GraphType

from src.preprocessing import load_documents

from src.entity_registration import create_entity_registries

from src.chunking import create_chunks

from src.candidate_pairing import select_candidate_pairs

from src.llm import llm_handler

from src.relationship_postprocessing import response_to_entities_handler, RelationshipPostProcessor

from src.knowledge_graph import KnowledgeGraph, RemovedRelationshipGraph
from src.evaluation import evaluation, evaluate_candidate_filtering

from typing import List
from rdflib import Graph

class ExperimentPipeline:

    def __init__(self, config, run_dir, input_dir = None, input_files = None):
        self.config: ExperimentConfig = config
        self.run_dir = run_dir
        self.input_dir = input_dir
        self.input_files = input_files

    def run(self):

        documents: List[FileData] = load_documents(self.input_files, self.input_dir)

        registries: List[EntityRegistry] = create_entity_registries(documents)

        chunks: ChunkDict = create_chunks(registries, documents, self.config.chunking_strategy, self.config.chunk_size)

        selected_pairs, removed_pairs = select_candidate_pairs(chunks, self.config.similarity_threshold, self.config.chunking_strategy)
        
        responses: ResponseDict = llm_handler(selected_pairs, self.config.chunking_strategy)
        
        source_relationships: List[SourceLevelRelationship] = response_to_entities_handler(responses, registries, self.config.chunking_strategy)
        
        relationships: List[Relationship] = RelationshipPostProcessor(source_relationships, documents).process()

        relationship_kg = KnowledgeGraph("inferred_relationship")
        relationship_kg.add_relationships(relationships)
        
        ground_truth_graph = KnowledgeGraph.graph_from_file(self.config.ground_truth_path, "ground_truth")
        
        removed_pairs_graph: Graph = RemovedRelationshipGraph(removed_pairs, self.config.chunking_strategy).create_graph()


        inference_results, candidate_filtering_results = evaluation(relationship_kg.graph, ground_truth_graph.graph, removed_pairs_graph)

        print(f"TP: {inference_results.tp}")
        print(f"FP: {inference_results.fp}")
        print(f"FN: {inference_results.fn}")

        print(f"\nQuery Inferred relationships result: ")
        for row in inference_results.result_fp_query:
            print(f"{row.inferredSourceSubject}, {row.inferredPredicate}, {row.inferredSourceObject}")

        print(f"\nRemoved relationships: {candidate_filtering_results.removed_relationships}")
        print(f"Query Removed relationships result: ")
        for row in candidate_filtering_results.result_removed_relationship_query:
            print(f"{row}")