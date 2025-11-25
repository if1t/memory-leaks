from chrome_js_heap_snapshot_parser import ChromeJsHeapSnapshotParser
import sys


def parse_heap_snapshot(file_path):
    with open(file_path, 'r', encoding='utf-8') as file:
        file_string = file.read()
        return ChromeJsHeapSnapshotParser(file_string)


def find_leaked_objects(parser1, parser2):
    node_dict1 = parser1.node_dict
    node_dict2 = parser2.node_dict

    leaked_objects = {}
    for object_id, node in node_dict2.items():
        if object_id not in node_dict1:
            leaked_objects[object_id] = node

    return leaked_objects


def build_parent_child_pairs(nodes):
    pairs = []
    for object_id, node in nodes.items():
        for edge in node.edges_to:
            parent_node = edge.from_object
            link_string = f"{node.class_name} — {parent_node.class_name}"
            pairs.append({
                'parent_id': parent_node.object_id,
                'child_id': object_id,
                'link_string': link_string,
                'context': node.string
            })

    return pairs


def find_common_pairs(all_pairs_list):
    if not all_pairs_list:
        return []

    common = {pair['link_string'] for pair in all_pairs_list[0]}

    for pairs in all_pairs_list[1:]:
        common &= {pair['link_string'] for pair in pairs}

    return [pair for pair in all_pairs_list[0] if pair['link_string'] in common]


def print_results(pairs, snapshot_paths):
    print(f"\nНайдено {len(pairs)} утечек памяти")

    for pair in pairs:
        print(f"Объект: {pair['link_string']}, {{{pair['child_id']}}}, {{{pair['parent_id']}}} ")

        if pair['context'] != '':
            print(f"  контекст: {pair['context']}")

    print(f"Снэпшот: {snapshot_paths[-1]}\n")


def main():
    if len(sys.argv) < 3:
        print("Использование: python script.py <snapshot1> <snapshot2> [snapshot3] [snapshot4]")
        sys.exit(1)

    snapshot_paths = sys.argv[1:]

    parsers = [parse_heap_snapshot(path) for path in snapshot_paths]

    all_pairs_list = []
    for i in range(len(parsers) - 1):
        leaked_nodes = find_leaked_objects(parsers[i], parsers[i + 1])
        pairs = build_parent_child_pairs(leaked_nodes)
        all_pairs_list.append(pairs)

    common_pairs = find_common_pairs(all_pairs_list)
    print_results(common_pairs, snapshot_paths)


if __name__ == '__main__':
    main()
