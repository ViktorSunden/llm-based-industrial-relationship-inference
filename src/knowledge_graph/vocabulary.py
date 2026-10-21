

from rdflib import Namespace


# ----------------------------------------------------------
# Vocabulary definitions used during RDF graph construction
# ----------------------------------------------------------

EX = Namespace("urn:thesis:provenance-graph-ai:")

HAS_PROVENANCE = EX.has_provenance

SUBJECT = EX.subject
PREDICATE = EX.predicate
OBJECT = EX.object

SOURCE_SUBJECT_ENTITY = EX.source_subject_entity
SOURCE_OBJECT_ENTITY = EX.source_object_entity

SUBJECT_DOCUMENT = EX.subject_document
OBJECT_DOCUMENT = EX.object_document

IS_SYMMETRIC = EX.is_symmetric
PREDICATE_DEFINITION = EX.predicate_definition

SUBJECT_CHUNK = EX.subject_chunk
OBJECT_CHUNK = EX.object_chunk