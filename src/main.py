
from src.parser import *
from src.preprocessing import *

import argparse

def main(input_file):

    json_data = load_json_file(input_file)
    print(json_data)

    json_preprocessed_text = json_preprocess_text(json_data, input_file)
    print(json_preprocessed_text)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(description="Provenance Graph AI - JSON Preprocessing")

    parser.add_argument(
        '--input',
        required=True,
        help='Path to the input JSON file'
    )

    args = parser.parse_args()

    main(args.input)