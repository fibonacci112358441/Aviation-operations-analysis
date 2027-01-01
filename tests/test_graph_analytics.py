from src.graph_analytics import (
    UnionFind,
    first_cycle_causing_edge
)


def test_union_find():

    uf = UnionFind([1, 2, 3])

    assert uf.union(1, 2) is True
    assert uf.union(2, 3) is True

    assert uf.find(1) == uf.find(3)

    assert uf.union(1, 3) is False


def test_triangle_cycle():

    nodes = [1, 2, 3]

    edges = [
        (1, 2),
        (2, 3),
        (3, 1)
    ]

    result = first_cycle_causing_edge(
        nodes, edges
    )

    assert result["edge_index"] == 3
    assert result["cycle_edge"] == (3, 1)
    assert result["cycle_length"] == 3

    assert result["cycle_path"][0] == (
        result["cycle_path"][-1]
    )


def test_acyclic_graph():

    nodes = [1, 2, 3, 4]

    edges = [
        (1, 2),
        (2, 3),
        (3, 4)
    ]

    assert first_cycle_causing_edge(
        nodes, edges
    ) is None


def test_disconnected_graph():

    nodes = [1, 2, 3, 4]

    edges = [
        (1, 2),
        (3, 4)
    ]

    assert first_cycle_causing_edge(
        nodes, edges
    ) is None


def test_four_node_cycle():

    nodes = [1, 2, 3, 4]

    edges = [
        (1, 2),
        (2, 3),
        (3, 4),
        (4, 1)
    ]

    result = first_cycle_causing_edge(
        nodes, edges
    )

    assert result["edge_index"] == 4
    assert result["cycle_length"] == 4