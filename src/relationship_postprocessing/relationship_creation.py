

from src.types.relationship import Provenance, Relationship
from src.types.postprocessing import SourceLevelRelationship
from src.types.preprocessing import FileData
from typing import List, Dict, Tuple
from src.config.experiment_config import ExperimentConfig


class RelationshipPostProcessor:

    def __init__(
            self, 
            source_entity_relationships: List[SourceLevelRelationship],
            experiment_config: ExperimentConfig,
            documents: List[FileData]
            ):

        self.source_entity_relationships = source_entity_relationships
        self.chunking_strategy = experiment_config.chunking_strategy
        self.chunk_size = experiment_config.chunk_size
        self.run_no = experiment_config.run_no
        self.documents = documents
        self.relationships: Dict[Tuple[str, str, str], Relationship] = {}

        self.provenance_counter = 0


    def generate_provenance(self, source_relationship: SourceLevelRelationship, provenance_id: int) -> Provenance:

        subject_document = None
        object_document = None

        for file in self.documents:
            if file.id_hash == source_relationship.subject.document_id:
                subject_document = file.get_file_name() + file.get_file_type()
            
            if file.id_hash == source_relationship.object.document_id:
                object_document = file.get_file_name() + file.get_file_type()

        provenance: Provenance = Provenance(
            provenance_id=f"prov_{provenance_id}",
            source_subject_entity=source_relationship.subject,
            source_object_entity=source_relationship.object,
            subject_document=subject_document,
            object_document=object_document,
            chunking_strategy=self.chunking_strategy,
            chunk_size=self.chunk_size,
            run_no=self.run_no,
        )

        return provenance

    def handle_relationship(self, source_relationship: SourceLevelRelationship, provenance_count: int) -> None:

        subject = source_relationship.root_subject
        predicate = source_relationship.predicate
        object = source_relationship.root_object

        provenance = self.generate_provenance(source_relationship, provenance_count)

        key = (
            subject.entity_id,
            predicate,
            object.entity_id
        )

        if key in self.relationships:
            self.relationships[key].provenance.append(provenance)
            return
        
        self.relationships[key] = Relationship(
            subject=subject,
            predicate=predicate,
            object=object,
            provenance=[provenance]
        )



    def process(self) -> List[Relationship]:

        for source_relationship in self.source_entity_relationships:
            self.handle_relationship(source_relationship, self.provenance_counter)

            self.provenance_counter += 1

        return list(self.relationships.values())
