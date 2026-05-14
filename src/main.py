
from src.parser import *

def main():

    json_data = load_json_file('data/test.json')
    print(json_data)

    xml_data = load_xml_file('data/test.xml')
    print_xml_element(xml_data)


if __name__ == "__main__":
    main()