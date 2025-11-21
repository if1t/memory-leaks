from chrome_js_heap_snapshot_parser import ChromeJsHeapSnapshotParser

def find_leaked_objects(parser1, parser2):
    node_dict1 = parser1.node_dict
    node_dict2 = parser2.node_dict

    leaked_objects = {}
    for object_id, node in node_dict2.items():
        if object_id not in node_dict1:
            leaked_objects[object_id] = node

    return leaked_objects

def main():
    with open('assets/contractor-before-waybill.heapsnapshot', 'r', encoding='utf-8') as file1:
        file_string1 = file1.read()

        parsed1 = ChromeJsHeapSnapshotParser(file_string1)
        print(parsed1)
        
    with open('assets/contractor-after-waybill.heapsnapshot', 'r', encoding='utf-8') as file2:
        file_string2 = file2.read()

        parsed2 = ChromeJsHeapSnapshotParser(file_string2)
        print(parsed2)
        
    leaked_nodes = find_leaked_objects(parsed1, parsed2)
    print(leaked_nodes)

if __name__ == '__main__':
    main()
