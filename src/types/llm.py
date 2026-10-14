
from dataclasses import dataclass
from typing import Dict, Tuple, List

@dataclass
class Response:
    chunk1_doc_id: str
    chunk2_doc_id: str
    chunk1_id: str
    chunk2_id: str

    response: str

ResponseDict = Dict[Tuple[str, str], List[Response]]