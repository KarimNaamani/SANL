from sanl.semantic.symbol_table import SymbolTable
from sanl.model import Node
from sanl.enums import NodeType


def make_node():

    return Node(

        kind=NodeType.FIGURE,

        attributes={},

    )


table = SymbolTable()

print("=== Empty table ===")

print(len(table))

assert len(table) == 0

print("OK")


print("\n=== Add symbol ===")

node = make_node()

table.add("figure1", node)

assert table.exists("figure1")

assert table.get("figure1") is node

assert len(table) == 1

print("OK")


print("\n=== __contains__ ===")

assert "figure1" in table

assert "unknown" not in table

print("OK")


print("\n=== Duplicate ===")

try:

    table.add("figure1", make_node())

    raise AssertionError("Duplicate not detected.")

except ValueError:

    print("OK")


print("\n=== Clear ===")

table.clear()

assert len(table) == 0

assert not table.exists("figure1")

print("OK")


print("\n=== All SymbolTable tests passed ===")