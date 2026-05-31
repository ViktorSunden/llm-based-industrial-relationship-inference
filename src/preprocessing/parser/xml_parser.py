

from lxml import etree

def load_xml_file(file_path: str) -> etree._Element | None:
    try:
        data = etree.parse(file_path)
        root: etree._Element = data.getroot()
        print(f"\nSuccessfully loaded XML file: {file_path}")
        return root
    except FileNotFoundError:
        print(f"File not found: {file_path}")
        return None
    except Exception as e:
        print(f"Error occurred while loading XML file: {file_path}")
        print(f"Error: {e}")
        return None

def print_xml_element(element: etree._Element):
    print(etree.tostring(element, pretty_print=True).decode('utf-8'))

def parse_xml_string(xml_string: str):
    return etree.fromstring(xml_string)

def save_xml_file(data: etree._Element, file_path: str):
    with open(file_path, 'wb') as file:
        file.write(
            etree.tostring(
                data, 
                pretty_print=True,
                xml_declaration=True,
                encoding='UTF-8'
                )
            )