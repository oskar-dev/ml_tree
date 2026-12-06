import math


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


def print_table(data: list, headers: list) -> None:
    print("\t".join(headers))

    for row in data:
        print("\t".join(row) + "\n")


def calc_entropy(p_values: list) -> float:
    result = 0.0

    for p in p_values:
        if p == 0:
            continue
        result += p * math.log2(p)

    return -result


def group_by_column(data: list, col: int, d_col: int) -> dict:

    map = {}

    for key in count_attr_value_column(data, col):
        dmap = {}
        for dkey in count_attr_value_column(data, d_col):
            dmap[dkey] = 0
        map[key] = dmap

    for row in data:
        map[row[col]][row[d_col]] += 1

    return map


def info(data: list, d_col: int = -1) -> float:
    if not data:
        return 0.0

    counts = count_attr_value_column(data, d_col)
    total_size = len(data)
    p_values = [count / total_size for count in counts.values()]  # <- normalize

    return calc_entropy(p_values)


def info_attr(data: list, col: int, d_col: int = -1) -> float:
    group = group_by_column(data, col, d_col)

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


# basic_headers = ["a1", "a2", "a3", "a4", "d"]
# basic_list = load("basic_data.txt", " ")
#
# print("========= BASIC DATA =========")
# print_table(basic_list, basic_headers)
# for i in range(4):
#     print(f"Unique count column: ({i}): ", count_unique_attr_column(basic_list, i))
#     print(f"Value count column: ({i}): ", count_attr_value_column(basic_list, i))
#
# print("========= ADVANCED DATA =========")
# advanced_list = load("advanced_data.txt", ";")
# print_table(advanced_list, basic_headers)
# for i in range(4):
#     print(f"Unique count column: ({i}): ", count_unique_attr_column(advanced_list, i))
#     print(f"Value count column: ({i}): ", count_attr_value_column(advanced_list, i))
#

test_headers = ["a1", "a2", "a3", "d"]
test_list = load("stocks.txt", " ")
# test_list = load("advanced_data.txt", ";")

# print(count_unique_attr_column(test_list, 2))
# print(
#     count_attr_value_column(test_list, 3)
# )  # <- suma elementów słownika dla której kolwiek kolumn to 'n'. Wszystkie kolumny mają taki sam wynik
#
# print(info(test_list, 4))
# print(info_attr(test_list, 3, 4))


# TODO: cleanup & normalize function names

print("info(T)=\t\t", info(test_list))

for x in range(len(test_headers) - 1):
    print(f"info(T, a{x + 1})=\t\t", info_attr(test_list, x))

    print(f"gain(T, a{x + 1})=\t\t", gain(x, test_list))
    print(f"split_info(T, a{x + 1})=\t", split_info(x, test_list))
    print(f"gain_ratio(T, a{x + 1})=\t", gain_ratio(x, test_list))
    print()

print(f"Choosen Attribute= \ta{choose_attribute(test_list) + 1}")
