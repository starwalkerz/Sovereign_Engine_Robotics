
import pytest

from causality_engine import CausalEvent, CausalPoset, interval


def make_poset():
    graph = CausalPoset()

    for name in ("A", "B", "C", "D"):
        graph.add_event(CausalEvent(name))

    graph.add_relation("A", "B")
    graph.add_relation("B", "C")
    graph.add_relation("C", "D")

    return graph


def test_reachability():
    graph = make_poset()
    assert graph.reachable("A", "D")
    assert not graph.reachable("D", "A")


def test_cycle_rejected():
    graph = make_poset()

    with pytest.raises(ValueError):
        graph.add_relation("D", "A")


def test_interval():
    graph = make_poset()
    result = interval(graph, "A", "D")

    assert result.cardinality == 2
    assert result.elements == {"B", "C"}


def test_topological_order():
    graph = make_poset()
    order = graph.topological_order()

    assert order.index("A") < order.index("B")
    assert order.index("B") < order.index("C")
    assert order.index("C") < order.index("D")


def test_transitive_closure():
    graph = make_poset()

    assert ("A", "D") in graph.transitive_closure()
