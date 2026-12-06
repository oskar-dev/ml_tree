class T:
    attribute_count: int


def load(path: str, separator: str) -> list:
    table = []

    with open(path, "r") as file:
        for line in file:
            table.append(line.replace("\n", "").split(separator))

    print(table)

    return table


load("/home/space/Projects/University/ml_tree/advanced_data.txt", ";")
