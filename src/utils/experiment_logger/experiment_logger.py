
from pathlib import Path
from typing import List, Any
from rdflib import Graph
import json
from enum import Enum

from src.types.entity import EntityRegistry
from src.types.chunking import ChunkDict, ChunkPairDict, Chunk
from src.types.llm import ResponseDict
from src.types.postprocessing import SourceLevelRelationship, ParsedTriple
from src.types.relationship import Relationship
from src.types.evaluation import InferenceResult, CandidateRemovalResult
from src.types.experiment_config import ExperimentConfig

# ----------------------------------------------------------
# Experiment Logger
#
# Handles the serialization and storage of experiment data,
# including chunks, candidate pairs, LLM responses, inferred
# relationships, knowledge graphs and evaluation results.
#
# Organizes output files into subdirectories within the
# experiment results directory.
# ----------------------------------------------------------
class ExperimentLogger:

    def __init__(self, run_dir: Path = Path("results")):

        self.run_dir = run_dir

    def save_json_file(
        self,
        subdirectory_file_path: str,
        data: Any,
    ) -> Path:
        
        output_path = self.run_dir / subdirectory_file_path
        output_path.parent.mkdir(parents=True, exist_ok=True)

        with output_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=2, ensure_ascii=False)

        return output_path

    def _serialize_chunk_content(
        self,
        chunk: Chunk,
        registry: EntityRegistry,
    ) -> list[dict[str, Any]]:
        if isinstance(chunk.content, str):
            serialized_entities = []

            for entity_id in chunk.entity_ids:
                entity = registry.get_entity_by_id(entity_id)

                serialized_entities.append({
                    "entity_id": entity.entity_id,
                    "attributes": [
                        {
                            "name": attr.name,
                            "value": attr.value,
                        }
                        for attr in entity.attributes
                    ],
                })

            return serialized_entities

        return [
            {"path": path, "value": value}
            for path, value in chunk.content
        ]

    def log_chunks(
        self,
        chunks: ChunkDict,
        registries: List[EntityRegistry],
    ) -> None:
        print("\nSerializing chunks into JSON...")

        registries_by_id = {
            registry.get_document_id(): registry
            for registry in registries
        }

        serializable_chunks: dict[str, list[dict[str, Any]]] = {}

        for document_id, document_chunks in chunks.items():
            registry = registries_by_id.get(document_id)

            if registry is None:
                raise ValueError(
                    f"Missing entity registry for document: {document_id}"
                )

            serializable_chunks[document_id] = [
                {
                    "chunk_id": chunk.id,
                    "content": self._serialize_chunk_content(chunk, registry),
                    "entity_ids": chunk.entity_ids,
                }
                for chunk in document_chunks
            ]

        print(f"Saving chunks to {self.run_dir}/chunks/chunks.json")
        self.save_json_file("chunks/chunks.json", serializable_chunks)

    def log_chunk_pairs(
        self,
        selected_pairs: ChunkPairDict,
        removed_pairs: ChunkPairDict,
    ) -> None:
        def serialize_pairs(
            pairs: ChunkPairDict,
        ) -> dict[str, list[dict[str, str]]]:
            return {
                f"{doc1_id}<->{doc2_id}": [
                    {
                        "chunk_pair_id": f"{pair.left.id}_{pair.right.id}",
                        "similarity_score:": f"{pair.similarity_score}",
                        "left_chunk": pair.left.id,
                        "right_chunk": pair.right.id,
                    }
                    for pair in chunk_pairs
                ]
                for (doc1_id, doc2_id), chunk_pairs in pairs.items()
            }

        self.save_json_file(
            "candidate_pairs/selected_pairs.json",
            serialize_pairs(selected_pairs),
        )
        self.save_json_file(
            "candidate_pairs/removed_pairs.json",
            serialize_pairs(removed_pairs),
        )

    
    def log_responses(self, responses: ResponseDict) -> None:
        print("\nSerializing LLM responses...")

        serializable_responses: dict[str, list[dict[str, Any]]] = {}

        for (doc1_id, doc2_id), document_responses in responses.items():
            pair_key = f"{doc1_id}<->{doc2_id}"
            serializable_responses[pair_key] = []

            for response in document_responses:
                try:
                    parsed_response = json.loads(response.response)
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"Invalid JSON response for chunks "
                        f"{response.chunk1_id} and {response.chunk2_id}"
                    ) from exc

                serializable_responses[pair_key].append({
                    "chunk1_doc_id": response.chunk1_doc_id,
                    "chunk2_doc_id": response.chunk2_doc_id,
                    "chunk_pair_id": f"{response.chunk1_id}<->{response.chunk2_id}",
                    "response": parsed_response,
                })

        print(f"Saving responses to {self.run_dir}/llm_responses/responses.json")
        self.save_json_file(
            "llm_responses/responses.json",
            serializable_responses,
        )

    def log_removed_duplicates(
        self,
        removed_duplicate_relationships: List[ParsedTriple],
    ) -> None:
        print("\nSerializing removed duplicate relationships...")

        serializable_duplicates: list[dict[str, Any]] = [
            {
                "subject_document_id": triple.subject_document_id,
                "subject_id": triple.subject_id,
                "predicate": triple.predicate,
                "object_document_id": triple.object_document_id,
                "object_id": triple.object_id,
                "subject_chunk_id": triple.subject_chunk_id,
                "object_chunk_id": triple.object_chunk_id,
            }
            for triple in removed_duplicate_relationships
        ]

        print(
            f"Saving {len(serializable_duplicates)} removed duplicates to "
            f"{self.run_dir}/removed_triples/removed_duplicates.json"
        )

        self.save_json_file(
            "removed_triples/removed_duplicates.json",
            serializable_duplicates,
        )

    def log_removed_invalid_triples(
            self,
            removed_invalid_triples: List[ParsedTriple],
        ) -> None:
            print("\nSerializing removed duplicate relationships...")
    
            serializable_duplicates: list[dict[str, Any]] = [
                {
                    "subject_document_id": triple.subject_document_id,
                    "subject_id": triple.subject_id,
                    "predicate": triple.predicate,
                    "object_document_id": triple.object_document_id,
                    "object_id": triple.object_id,
                    "subject_chunk_id": triple.subject_chunk_id,
                    "object_chunk_id": triple.object_chunk_id,
                }
                for triple in removed_invalid_triples
            ]
    
            print(
                f"Saving {len(serializable_duplicates)} removed duplicates to "
                f"{self.run_dir}/removed_triples/removed_invalid.json"
            )
    
            self.save_json_file(
                "removed_triples/removed_invalid.json",
                serializable_duplicates,
            )

    def log_source_relationships(
        self,
        source_level_relationships: List[SourceLevelRelationship],
    ) -> None:
        print("\nSerializing source-level relationships...")

        serializable_relationships = [
            {
                "subject": relationship.subject.entity_id,
                "root_subject": relationship.root_subject.entity_id,
                "predicate": relationship.predicate,
                "object": relationship.object.entity_id,
                "root_object": relationship.root_object.entity_id,
                "subject_chunk_id": relationship.subject_chunk_id,
                "object_chunk_id": relationship.object_chunk_id,
            }
            for relationship in source_level_relationships
        ]

        print(
            f"Saving {len(serializable_relationships)} source-level relationships "
            f"to {self.run_dir}/relationships/source_relationships.json"
        )

        self.save_json_file(
            "relationships/source_relationships.json",
            serializable_relationships,
        )


    def log_relationships(
        self,
        relationships: List[Relationship],
    ) -> None:
        serializable_relationships = [
            {
                "subject": relationship.subject.entity_id,
                "predicate": relationship.predicate,
                "object": relationship.object.entity_id,
                "provenance": [
                    {
                        "provenance_id": provenance.provenance_id,
                        "source_subject_entity": provenance.source_subject_entity.entity_id,
                        "source_object_entity": provenance.source_object_entity.entity_id,
                        "subject_document": provenance.subject_document,
                        "object_document": provenance.object_document,
                        "subject_chunk_id": provenance.subject_chunk_id,
                        "object_chunk_id": provenance.object_chunk_id,
                    }
                    for provenance in relationship.provenance
                ],
            }
            for relationship in relationships
        ]

        print(
            f"Saving {len(serializable_relationships)} relationships "
            f"to {self.run_dir}/relationships/relationships.json"
        )

        self.save_json_file(
            "relationships/relationships.json",
            serializable_relationships,
        )

    def log_inferred_relationship_kg(self, graph: Graph) -> None:
        output_path = self.run_dir / "knowledge_graphs/inferred_relationships.ttl"
        graph.serialize(destination=str(output_path), format="turtle")

    def log_experiment_results(
        self,
        inference_result: InferenceResult,
        candidate_removal_result: CandidateRemovalResult,
        experiment_config: ExperimentConfig,
    ) -> None:
        print(f"\nSaving results...")

        strategy = experiment_config.chunking_strategy
        if isinstance(strategy, Enum):
            strategy = strategy.value
        # Save evaluation metrics as JSON.
        results = {
            "experiment_config": {
                "chunking_strategy": strategy,
                "chunk_size": experiment_config.chunk_size,
                "similarity_matching": experiment_config.similarity_matching,
                "similarity_threshold": experiment_config.similarity_threshold,
                "embedding_model": experiment_config.embedding_model,
                "predicate_set_path": str(experiment_config.predicate_set_path),
                "ground_truth_path": str(experiment_config.ground_truth_path)
            },
            "inference": {
                "ground_truth_relationships": inference_result.ground_truth_relationships,
                "inferred_relationships": inference_result.inferred_relationships,
                "removed_invalid_triples": inference_result.removed_invalid_triples,
                "tp": inference_result.tp,
                "fp": inference_result.fp,
                "fn": inference_result.fn,
                "precision": inference_result.precision,
                "recall": inference_result.recall,
                "f1_score": inference_result.f1_score,
            },
            "candidate_filtering": {
                # Replace these fields with the actual fields in CandidateRemovalResult.
                "ground_truth_relationships_removed": candidate_removal_result.removed_relationships,
                "removed_candidate_chunk_pairs": candidate_removal_result.removed_pairs,
                "total_candidate_chunk_pairs": candidate_removal_result.total_pairs
            },
        }

        self.save_json_file(
            "evaluation_results/results.json",
            results,
        )
        print(f"\nStored experiment results at: {self.run_dir}/evaluation_results/results.json")

        self.save_json_file(
            "evaluation_results/tp_query_result.json",
            inference_result.tp_query_result
        )
        print(f"\nStored tp_query_result at: {self.run_dir}/evaluation_results/tp_query_result.json")

        self.save_json_file(
            "evaluation_results/fn_query_result.json",
            inference_result.fn_query_result
        )
        print(f"\nStored fp_query_result at: {self.run_dir}/evaluation_results/fn_query_result.json")

        self.save_json_file(
            "evaluation_results/fp_query_result.json",
            inference_result.fp_query_result
        )
        print(f"\nStored fp_query_result at: {self.run_dir}/evaluation_results/fp_query_result.json")

        self.save_json_file(
            "evaluation_results/removed_relationships_query_result.json",
            candidate_removal_result.removed_relationships_query_result
        )
        print(f"\nStored removed_relationships_query_result at: {self.run_dir}/evaluation_results/removed_relationships_query_result.json")

        # Save the inference evaluation graph.
        inference_result.evaluation_graph.serialize(
            destination=self.run_dir / "knowledge_graphs/inference_evaluation_graph.ttl",
            format="turtle",
        )
        print(f"\nStored relationship inference evaluation graph at: {self.run_dir}/evaluation/inference_evaluation.ttl")

        # Save the candidate-removal evaluation graph.
        candidate_removal_result.evaluation_graph.serialize(
            destination=self.run_dir / "knowledge_graphs/candidate_filtering_evaluation_graph.ttl",
            format="turtle",
        )
        print(f"\nStored relationship removal evaluation graph at: {self.run_dir}/evaluation/candidate_filtering_evaluation.ttl")