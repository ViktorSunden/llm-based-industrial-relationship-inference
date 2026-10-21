

from src.types.relationship import Provenance, Relationship
from src.types.postprocessing import SourceLevelRelationship
from src.types.preprocessing import FileData
from src.types.predicates import PredicateSet
from typing import List, Dict, Tuple

# ----------------------------------------------------------
# Post-processes source-level relationships into canonical root-level relationships.
#
# The processor resolves each SourceLevelRelationship using its root entities
# and predicate specification. Symmetric relationships are canonicalized into
# a deterministic order based on document ID and entity ID, allowing equivalent source
# relationships to be grouped under a single root-level Relationship.
#
# Each source-level relationship generates a Provenance record that preserves
# the original source entities, document IDs, and chunk IDs. When multiple
# source-level relationships resolve to the same root-level relationship,
# their provenance records are accumulated under that Relationship.
#
# The processor returns the resulting root-level relationships, each with its
# associated provenance records.
#
# The class requires the defined predicate set, list of used filedata objects
# and a list of SourceLevelRelationship
# ----------------------------------------------------------
class RelationshipPostProcessor:

    def __init__(
            self, 
            source_entity_relationships: List[SourceLevelRelationship],
            documents: List[FileData],
            predicate_set: PredicateSet
            ):

        self.source_entity_relationships = source_entity_relationships
        self.documents = documents
        self.relationships: Dict[Tuple[str, str, str, str, str], Relationship] = {}
        self.predicate_set = predicate_set

        self.provenance_counter = 0

    # ----------------------------------------------------------
    # Function for generating a Provenance instance for one SourceLevelRelationship
    # ----------------------------------------------------------
    def generate_provenance(self, source_relationship: SourceLevelRelationship, provenance_id: int) -> Provenance:

        provenance: Provenance = Provenance(
            provenance_id=f"prov_{provenance_id}",
            source_subject_entity=source_relationship.subject,
            source_object_entity=source_relationship.object,
            subject_document=source_relationship.subject.document_id,
            object_document=source_relationship.object.document_id,
            subject_chunk_id=source_relationship.subject_chunk_id,
            object_chunk_id=source_relationship.object_chunk_id
        )

        return provenance

    # ----------------------------------------------------------
    # Function for canonicalizing symmetric relationships on the
    # root level, source level entities and chunk ids stay the same for provenance
    #
    # Creates keys of the two root entities and documents and compares the keys
    # providing a deterministic canonical representation of the relationship
    # Since the documents are compared first, the canonicalization is based on
    # document order
    #
    # This is done to create only one root-level relationship while retaining
    # the original source of truth / relationship direction
    # ----------------------------------------------------------
    def canonicalize_relationship(self, source_relationship: SourceLevelRelationship) -> SourceLevelRelationship:

        root_subject = source_relationship.root_subject
        root_object = source_relationship.root_object

        subject_key = (root_subject.document_id, root_subject.entity_id)
        object_key = (root_object.document_id, root_object.entity_id)

        # reverses root relationship
        if object_key < subject_key:

            return SourceLevelRelationship(
                root_subject=root_object,
                root_object=root_subject,
                predicate=source_relationship.predicate,
                subject=source_relationship.subject,
                object=source_relationship.object,
                subject_chunk_id=source_relationship.subject_chunk_id,
                object_chunk_id=source_relationship.object_chunk_id,
            )

        # else same
        return source_relationship

    # ----------------------------------------------------------
    # Function that converts SourceLevelRelationships into Relationships
    # and Provenance objects
    #
    # First checks if the predicate used in the relationship is symmetric
    # If true: canonicalize_relationship, canonicalizes the root relationship
    # by document_id
    # Else: continue
    #
    # Then, Provenance is generated using generate_provenance
    #
    # Then, creates a unique root relationship key using root_entity_ids, document_ids and predicate
    # from respective SourceLevelRelationship
    # Using a dict: 
    # If key/root relationship exists: just add new provenance to existing root Relationship
    # Else: Create new Relationship and add provenance record
    # ----------------------------------------------------------
    def handle_relationship(self, source_relationship: SourceLevelRelationship, provenance_count: int) -> None:

        s_relationship = source_relationship

        predicate_spec = self.predicate_set.get(s_relationship.predicate)

        if predicate_spec is None:
            raise ValueError(f"Unknown predicate: {source_relationship.predicate}")

        if predicate_spec.symmetric:
            s_relationship = self.canonicalize_relationship(source_relationship)

        subject = s_relationship.root_subject
        predicate = s_relationship.predicate
        object = s_relationship.root_object

        provenance: Provenance = self.generate_provenance(s_relationship, provenance_count)

        key = (
            subject.entity_id,
            predicate,
            object.entity_id,
            subject.document_id,
            object.document_id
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

    # ----------------------------------------------------------
    # Main processing function that turns all sourcelevelrelationships
    # into Relationships and Provenance using handle_relationship
    # Uses a provenance counter to assign provenance_ids incrementally
    # ----------------------------------------------------------
    def process(self) -> List[Relationship]:

        print(f"\nStarting relationship creation...")
        for source_relationship in self.source_entity_relationships:
            self.handle_relationship(source_relationship, self.provenance_counter)

            self.provenance_counter += 1
        
        source_count = len(self.source_entity_relationships)
        relationship_count = len(self.relationships)
        provenance_count = sum(
            len(relationship.provenance)
            for relationship in self.relationships.values()
        )
        
        print(f"\nProcessed {source_count} source-level relationships")
        print(f"Created {relationship_count} root-level relationships")
        print(f"Created {provenance_count} provenance entries")

        return list(self.relationships.values())
