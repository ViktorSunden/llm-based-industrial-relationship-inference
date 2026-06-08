
from dataclasses import dataclass

@dataclass
class Response:
    chunk1_doc_id: str
    chunk2_doc_id: str

    response: str

