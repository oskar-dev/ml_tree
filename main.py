import math


class Node:
    name: str
    parent: object
    data: list
    children: list

    def __str__(self) -> str:
        s = f"[{self.name}]({self.data})"
        if len(self.children) > 0:
            for child in self.children:
                s += " \n\t -> " + child.__str__()
        return s


def create_node(data: list) -> Node:
    node = Node()
    node.data = data
    node.children = []
    node.parent = None
    return node


def load(path: str, separator: str) -> list:
    table = []
    with open(path, "r") as file:
        for line in file:
            table.append(line.replace("\n", "").split(separator))

    file.close()

    return table


def read_column(data: list, col: int) -> list:
    buf = []
    for y in range(len(data)):
        row = data[y]
        buf.append(row[col])
    return buf


def count_unique_attr_column(data: list, col: int) -> int:
    buf = read_column(data, col)

    return len(set(buf))


def count_attr_value_column(data: list, col: int) -> dict:
    buf = read_column(data, col)

    count_table = {}

    for key in list(set(buf)):
        count_table[key] = 0

    for value in buf:
        count_table[value] += 1

    return count_table


def calc_entropy(p_values: list) -> float:
    result = 0.0

    for p in p_values:
        if p == 0:
            continue
        result += p * math.log2(p)

    return -result


def group_by_column(data: list, col: int) -> dict:

    map = {}

    for key in count_attr_value_column(data, col):
        dmap = {}
        for dkey in count_attr_value_column(data, -1):
            dmap[dkey] = 0
        map[key] = dmap

    for row in data:
        map[row[col]][row[-1]] += 1

    return map


def info(t: list) -> float:
    if not t:
        return 0.0

    counts = count_attr_value_column(t, -1)
    total_size = len(t)
    p_values = []
    for count in counts.values():
        p_values.append(count / total_size)

    return calc_entropy(p_values)


def info_attr(t: list, col: int) -> float:
    group = group_by_column(t, col)

    attr_entropy = 0

    total_size = 0
    for a in group:
        size = 0
        for x in group[a]:
            size += group[a][x]
        total_size += size

    for a in group:
        size = 0
        for x in group[a]:
            size += group[a][x]

        weight = size / total_size
        entropy = calc_entropy([x / size for x in group[a].values()])
        attr_entropy += weight * entropy

    return attr_entropy


def gain(x: int, t: list) -> float:
    return info(t) - info_attr(t, x)


def gain_ratio(x: int, t: list) -> float:
    si = split_info(x, t)
    if si == 0:
        return 0
    return gain(x, t) / si


def split_info(x: int, t: list) -> float:
    attrs = count_attr_value_column(t, x)
    T = sum(attrs.values())

    vals = []
    for Ti in attrs.values():
        vals.append(Ti / T)

    return calc_entropy(vals)


def choose_attribute(t: list) -> int:
    lastRatio = 0
    a = 0
    for x in range(len(t[0]) - 1):
        ratio = gain_ratio(x, t)
        if ratio > lastRatio:
            lastRatio = ratio
            a = x
    return a


# builds decision tree
# returns root of the tree
def build_tree(T: list) -> Node:
    root = create_node(T)
    root.name = "root"
    col = choose_attribute(T)

    data = count_attr_value_column(T, col)
    for key in data:
        branch = create_node(data[key])
        branch.name = key
        branch.parent = root
        root.children.append(branch)

    return root


test_headers = ["a1", "a2", "a3", "d"]
test_list = load("data/breast_cancer/breast-cancer.data", ",")

# TODO: cleanup & normalize function names

print("info(T)=\t\t", info(test_list))

for x in range(len(test_headers) - 1):
    print(f"count_attr_value -> a{x + 1}=\t", count_attr_value_column(test_list, x))
    print(f"count_unique_attr -> a{x + 1}=\t", count_unique_attr_column(test_list, x))

    print(f"info(T, a{x + 1})=\t\t", info_attr(test_list, x))

    print(f"gain(T, a{x + 1})=\t\t", gain(x, test_list))
    print(f"split_info(T, a{x + 1})=\t", split_info(x, test_list))
    print(f"gain_ratio(T, a{x + 1})=\t", gain_ratio(x, test_list))
    print()

print(f"Choosen Attribute= \ta{choose_attribute(test_list) + 1}")

print("Tree=\t", build_tree(test_list))
