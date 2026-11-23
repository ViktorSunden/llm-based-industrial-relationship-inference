

from src.types.preprocessing import FileData
from src.types.entity import EntityRegistry
from src.types.experiment_config import ExperimentConfig
from src.types.chunking import ChunkDict, ChunkPairDict
from src.types.llm import ResponseDict
from src.types.postprocessing import SourceLevelRelationship, ParsedTriple
from src.types.relationship import Relationship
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
from pathlib import Path

# ----------------------------------------------------------
# Experiment Pipeline
#
# Coordinates and executes the complete relationship
# inference pipeline, from input document loading to
# knowledge graph construction and evaluation.
#
# The pipeline handles:
# - Document loading and entity registration
# - Chunking and candidate pair selection
# - LLM-based relationship inference
# - Relationship parsing, post-processing and validation
# - Knowledge graph construction
# - Evaluation of inferred relationships and candidate filtering
#
# Also logs the experiment results using the ExperimentLogger for reproducibility and analysis.
# ----------------------------------------------------------

class ExperimentPipeline:

    def __init__(self, config: ExperimentConfig, predicate_set: PredicateSet, run_dir, input_dir = None, input_files = None):
        self.config: ExperimentConfig = config
        self.run_dir = run_dir
        self.predicate_set = predicate_set
        self.input_dir = input_dir
        self.input_files = input_files

    def run(self):

        log_path = Path(self.run_dir) / "terminal.log"

        print(
            "Starting experiment run...\n"
            f"Experiment log: {log_path}\n"
            "\nExperiment configuration:"
            f"\nChunk size: {self.config.chunk_size}"
            f"\nChunking strategy: {self.config.chunking_strategy.value}"
            f"\nSimilarity matching: {self.config.similarity_matching}"
            f"\nSimilarity threshold: {self.config.similarity_threshold}"
            f"\nEmbedding model: {self.config.embedding_model}"
            f"\nGround truth path: {self.config.ground_truth_path}"
            f"\nPredicate set path: {self.config.predicate_set_path}"
        )

        print(
            f"Input directory: {self.input_dir}"
            if self.input_dir
            else f"Input files: {self.input_files}"
        )

        logger = ExperimentLogger(self.run_dir)

        # load all input files into FileData
        documents: List[FileData] = load_documents(self.input_files, self.input_dir)

        # create registers for all FileData
        registries: List[EntityRegistry] = create_entity_registries(documents)

        # chunk all registers according to chunk size and strategy, returns dict( document_id, chunklist )
        chunks: ChunkDict = create_chunks(registries, documents, self.config.chunking_strategy, self.config.chunk_size)

        logger.log_chunks(chunks, registries)
        
        selected_pairs: ChunkPairDict
        removed_pairs: ChunkPairDict
        # similarity matching for all chunks, uses embedding score. if similarity matching is false returns all unique chunk pair combinations
        selected_pairs, removed_pairs = select_candidate_pairs(chunks, self.config.similarity_threshold, self.config.embedding_model, self.config.similarity_matching)

        selected_pairs_int = sum(len(pairs) for pairs in selected_pairs.values())
        removed_pairs_int = sum(len(pairs) for pairs in removed_pairs.values())

        total_pairs_int = selected_pairs_int + removed_pairs_int

        logger.log_chunk_pairs(selected_pairs, removed_pairs)

        
        # llm inference on the selected chunk pairs, need chunking strategy and defined predicate set, returns dict((doc1_id, doc2_id), responses )
        responses: ResponseDict = llm_handler(selected_pairs, self.config.chunking_strategy, self.predicate_set)

        logger.log_responses(responses)

        source_relationships: List[SourceLevelRelationship]           
        removed_duplicates: List[ParsedTriple]
        removed_invalid_triples: List[ParsedTriple]
        # parses responses into source level relationships and removes relationship duplicates, returns both as lists
        source_relationships, removed_duplicates, removed_invalid_triples = response_to_entities_handler(responses, registries, self.config.chunking_strategy, self.predicate_set)

        removed_invalid_triples_int = len(removed_invalid_triples)

        logger.log_removed_duplicates(removed_duplicates)
        logger.log_source_relationships(source_relationships)


        # relationship creation, collapses relationships to root level and attaches provenance as source relationships
        relationships: List[Relationship] = RelationshipPostProcessor(source_relationships, documents, self.predicate_set).process()

        logger.log_relationships(relationships)
        
        # rdf representation of predicates with symmetry flag
        predicate_graph: Graph = create_predicate_graph(self.predicate_set)

        # loads ground truth rdf graph from path specified in config file
        ground_truth_graph = KnowledgeGraph.graph_from_file(self.config.ground_truth_path, "ground_truth")
        
        # generates rdf graph of inferred relationships and provenance
        relationship_kg = KnowledgeGraph("inferred_relationship")
        relationship_kg.add_relationships(relationships)

        logger.log_inferred_relationship_kg(relationship_kg.graph)

        # creates graph of possible removed relationships from the removed chunk pairs
        removed_pairs_graph: Graph = RemovedRelationshipGraph(removed_pairs, self.config.chunking_strategy).create_graph()

        inference_results: InferenceResult
        candidate_filtering_results: CandidateRemovalResult
        # evaluation of inferred relationships and removed relationships, querying the graphs together
        inference_results, candidate_filtering_results = evaluation(relationship_kg.graph, 
                                                                    ground_truth_graph.graph, 
                                                                    predicate_graph, 
                                                                    removed_pairs_graph,
                                                                    total_pairs_int,
                                                                    removed_pairs_int,
                                                                    removed_invalid_triples_int)

        logger.log_experiment_results(inference_results, candidate_filtering_results, self.config)