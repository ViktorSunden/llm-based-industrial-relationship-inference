

from src.parser import load_json_file, load_xml_file
from src.preprocessing import preprocess_text
from src.llm import generate_response

from pathlib import Path
import argparse

def collect_files(input_files=None, input_dir=None):
    files = []

    if input_files:
        files.extend(Path(f) for f in input_files)

    if input_dir:
        files.extend(Path(input_dir).glob("*"))

    files = [
        f for f in files
        if f.is_file() and f.suffix in ['.json', '.xml']
    ]

    print(f"\nCollected files: {files}")

    return files


def process_file(file_path: Path):

    data = None
    
    if file_path.suffix == '.json':
        data = load_json_file(file_path)

    elif file_path.suffix == '.xml':
        data = load_xml_file(file_path)

    if data is None:
        print(f"Skipping file due to loading error: {file_path}")
        return []
    
    return preprocess_text(data)

def main(args):

    if not args.input and not args.input_dir:
        print("Error: Please provide at least one input file or an input directory.")
        return

    files = collect_files(args.input, args.input_dir)

    processed_data = [
        {"file": file, "data": process_file(file)}
        for file in files
    ]

    for item in processed_data:
        print(f"\nProcessed data for {item['file']}:")
        print("")

        for line in item['data']:
            print(line)
  
    return processed_data


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Provenance Graph AI - JSON Preprocessing")

    parser.add_argument(
        '--input',
        nargs='+',
        help='One or more input file paths (JSON or XML)'
    )

    parser.add_argument(
        '--input_dir',
        type=str,
        help='Directories containing input files (JSON or XML)'
    )

    args = parser.parse_args()

    main(args)