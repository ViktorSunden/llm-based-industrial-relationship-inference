

from rdflib import Namespace

EX = Namespace("urn:thesis:provenance-graph-ai:")

SAME_AS = EX.same_as
RELATED_TO = EX.related_to
LOCATED_IN = EX.located_in

HAS_PROVENANCE = EX.has_provenance
SUBJECT = EX.subject
PREDICATE = EX.predicate
OBJECT = EX.object

SOURCE_SUBJECT_ENTITY = EX.source_subject_entity
SOURCE_OBJECT_ENTITY = EX.source_object_entity
SUBJECT_DOCUMENT = EX.subject_document
OBJECT_DOCUMENT = EX.object_document

CHUNKING_STRATEGY = EX.chunking_strategy
CHUNK_SIZE = EX.chunk_size
RUN_NO = EX.run_no