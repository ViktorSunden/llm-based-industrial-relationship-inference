

import hashlib
import json
from lxml import etree
from pathlib import Path
from typing import Any, List, Tuple



FlatItem = Tuple[str, str] # (key, value) pairs for flattened JSON items

FlatItemList = List[FlatItem]


class FileData:
    def __init__(self, file_path: str, data: Any):
        self.file_path = Path(file_path)
        self.file_name = self.file_path.stem
        self.file_type = self.file_path.suffix
        self.data = data
        self.normalized_data: FlatItemList = None
        self._id_Hash = self.generate_id_hash()

    @property
    def id_hash(self) -> str:
        return self._id_Hash

    def set_normalized_data(self, normalized_data: FlatItemList):
        self.normalized_data = normalized_data

    def canonical_content(self) -> str:

        if self.file_path.suffix == ".json":
            return json.dumps(self.data, sort_keys=True, separators=(",", ":"))
        
        elif self.file_path.suffix == ".xml":
            return etree.tostring(self.data, method="c14n").decode("utf-8")

        else:
            raise ValueError("Unsupported file type: {self.file_path.suffix}")
    
    def generate_id_hash(self):

        content = self.canonical_content()

        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    def get_file_name(self):
        return self.file_name
    
    def get_data(self):
        return self.data
    
    def get_file_path(self):
        return self.file_path

    def get_file_type(self):
        return self.file_type
    
    def get_normalized_data(self):
        return self.normalized_data
    
