

from src.types.preprocessing import FileData
from src.types.entity import EntityRegistry
from src.types.experiment_config import ExperimentConfig
from src.types.chunking import ChunkDict, ChunkPairDict
from src.types.llm import ResponseDict
from src.types.postprocessing import SourceLevelRelationship, ParsedTriple
from src.types.relationship import Relationship, GraphType
from src.types.predicates import PredicateSet
from src.types.evaluation import InferenceResult, CandidateRemovalResult

from src.utils.experiment_logger import ExperimentLogger

from src.preprocessing.parser import load_documents

from src.entity_registration import create_entity_registries

from src.chunking import create_chunks

from src.candidate_pairing import select_candidate_pairs

from src.llm import llm_handler

from src.relationship_postprocessing import response_to_entities_handler, RelationshipPostProcessor

from src.knowledge_graph import KnowledgeGraph, RemovedRelationshipGraph, create_predicate_graph
from src.evaluation import evaluation

from typing import List
from rdflib import Graph

class ExperimentPipeline:

    def __init__(self, config: ExperimentConfig, predicate_set: PredicateSet, run_dir, input_dir = None, input_files = None):
        self.config: ExperimentConfig = config
        self.run_dir = run_dir
        self.predicate_set = predicate_set
        self.input_dir = input_dir
        self.input_files = input_files

    def run(self):

        logger = ExperimentLogger(self.run_dir)

        documents: List[FileData] = load_documents(self.input_files, self.input_dir)

        registries: List[EntityRegistry] = create_entity_registries(documents)

        chunks: ChunkDict = create_chunks(registries, documents, self.config.chunking_strategy, self.config.chunk_size)

        logger.log_chunks(chunks, registries)
        
        selected_pairs: ChunkPairDict
        removed_pairs: ChunkPairDict
        selected_pairs, removed_pairs = select_candidate_pairs(chunks, self.config.similarity_threshold, self.config.similarity_matching)

        logger.log_chunk_pairs(selected_pairs, removed_pairs)

        
        responses: ResponseDict = llm_handler(selected_pairs, self.config.chunking_strategy, self.predicate_set)

        logger.log_responses(responses)

        source_relationships: List[SourceLevelRelationship]               
        removed_duplicates: List[ParsedTriple]
        source_relationships, removed_duplicates = response_to_entities_handler(responses, registries, self.config.chunking_strategy, self.predicate_set)

        logger.log_removed_duplicates(removed_duplicates)
        logger.log_source_relationships(source_relationships)

        relationships: List[Relationship] = RelationshipPostProcessor(source_relationships, documents, self.predicate_set).process()

        logger.log_relationships(relationships)

        predicate_graph: Graph = create_predicate_graph(self.predicate_set)
        
        predicate_graph.serialize(
            destination="data/predicate_set/predicateV1.ttl",
            format="turtle"
        )
        
        ground_truth_graph = KnowledgeGraph.graph_from_file(self.config.ground_truth_path, "ground_truth")

        relationship_kg = KnowledgeGraph("inferred_relationship")
        relationship_kg.add_relationships(relationships)

        logger.log_inferred_relationship_kg(relationship_kg.graph)
        
        removed_pairs_graph: Graph = RemovedRelationshipGraph(removed_pairs, self.config.chunking_strategy).create_graph()

        inference_results: InferenceResult
        candidate_filtering_results: CandidateRemovalResult
        inference_results, candidate_filtering_results = evaluation(relationship_kg.graph, ground_truth_graph.graph, predicate_graph, removed_pairs_graph)

        print(f"\nTotal GT Relationships: {inference_results.total_ground_truth_relationships}")
        print(f"\nTP: {inference_results.tp}")
        print(f"FP: {inference_results.fp}")
        print(f"FN: {inference_results.fn}")


        print(f"\nRemoved relationships: {candidate_filtering_results.removed_relationships}")