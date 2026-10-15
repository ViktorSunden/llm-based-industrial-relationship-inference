

from pathlib import Path
from src.utils import load_json_file, load_xml_file
from src.preprocessing.normalization import preprocess_text
from src.types import FileData
from typing import List

SUPPORTED_FILE_TYPES = {".json", ".xml"}


#------------------------------------
# Main Document loading Function,
# Loads all input files into FileData objects
#------------------------------------
def load_documents(
    input_files: list[str] | None = None,
    input_dir: str | None = None,
) -> List[FileData]:

    file_paths = collect_files(input_files, input_dir)

    documents: List[FileData] = []

    for file_path in file_paths:
        document = process_file(file_path)

        if document is not None:
            documents.append(document)

    return documents


#------------------------------------
# Collects the input file paths from the input directory or
# input files specified in the command line. Ensures file types .json | .xml
#------------------------------------
def collect_files(
    input_files: list[str] | None = None,
    input_dir: str | None = None,
) -> List[Path]:

    files = []

    if input_files:
        files.extend(Path(file) for file in input_files)

    if input_dir:
        files.extend(Path(input_dir).glob("*"))

    files: List[Path] = [
        file
        for file in files
        if file.is_file() and file.suffix in SUPPORTED_FILE_TYPES
    ]

    print(f"\nCollected {len(files)} input files")

    return files

#------------------------------------
# Loads a json or xml file and constructs path-value
# representations
#------------------------------------
def process_file(file_path: Path) -> FileData | None:

    if file_path.suffix == ".json":
        data = load_json_file(file_path)
        if data is None:
            print(f"Skipping file due to loading error: {file_path}")
            return None
        validate_json_root(data, file_path)

    elif file_path.suffix == ".xml":
        data = load_xml_file(file_path)

    else:
        raise ValueError(f"Invalid file format: {file_path}")

    if data is None:
        print(f"Skipping file due to loading error: {file_path}")
        return None

    file_data = FileData(file_path, data)

    preprocess_text(file_data)

    return file_data


#------------------------------------
# Ensures no arrays in the root of the JSON file,
# has to be a dict {}
#------------------------------------
def validate_json_root(data: object, filepath: Path) -> None:
    if not isinstance(data, dict):
        raise ValueError(
            f"JSON document {filepath.name} must have an object "
            f"at the root, got {type(data).__name__}"
        )


