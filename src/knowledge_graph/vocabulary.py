

from rdflib import Namespace

EX = Namespace("urn:thesis:provenance-graph-ai:")


SAME_AS = EX.same_as
RELATED_TO = EX.related_to
LOCATED_IN = EX.located_in

HAS_PROVENANCE = EX.has_provenance
SUBJECT = EX.subject
PREDICATE = EX.predicate
OBJECT = EX.object

SOURCE_ENTITY_A = EX.source_entity_a
SOURCE_ENTITY_B = EX.source_entity_b
DOCUMENT_A = EX.document_a
DOCUMENT_B = EX.document_b

CHUNKING_STRATEGY = EX.chunking_strategy
CHUNK_SIZE = EX.chunk_size
RUN_NO = EX.run_no