

from pathlib import Path
from typing import Any, List, Tuple



FlatItem = Tuple[str, str] # (key, value) pairs for flattened JSON items

FlatItemList = List[FlatItem]


class FileData:
    def __init__(self, file_path: str, data: Any):
        self.file_path = Path(file_path)
        self.data = data
        self.normalized_data: FlatItemList = None

    @property
    def document_id(self) -> str:
        return self.file_path.name

    def set_normalized_data(self, normalized_data: FlatItemList):
        self.normalized_data = normalized_data
    
    def get_file_name(self):
        return self.file_path.stem
    
    def get_data(self):
        return self.data
    
    def get_file_path(self):
        return self.file_path

    def get_file_type(self):
        return self.file_path.suffix
    
    def get_normalized_data(self):
        return self.normalized_data
    
