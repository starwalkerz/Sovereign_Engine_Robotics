
from causality_engine import (
    CausalEvent,
    CausalPoset,
    HorizonDetector,
    CausalAttractor,
    BottleneckScanner,
    causal_clusters,
    analyse_regimes,
)


def make_graph():
    graph = CausalPoset()

    for name in ("A", "B", "C", "D"):
        graph.add_event(CausalEvent(name, measure=1.0))

    graph.add_relation("A", "B")
    graph.add_relation("B", "C")
    graph.add_relation("C", "D")

    return graph


def test_clusters():
    graph = make_graph()

    assert len(causal_clusters(graph)) == 1


def test_attractors():
    graph = make_graph()
    results = CausalAttractor().analyse(graph)

    assert results[0].event_id == "A"


def test_horizons():
    graph = make_graph()
    results = HorizonDetector().analyse(graph)

    assert len(results) == 4


def test_bottlenecks():
    graph = make_graph()
    results = BottleneckScanner().analyse(graph)

    assert results
    assert results[0].disconnected_pairs > 0


def test_regimes():
    graph = make_graph()
    results = analyse_regimes(graph)

    assert len(results) == 4
