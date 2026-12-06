
"""Causal partially ordered set."""

from collections import defaultdict, deque

from .events import CausalEvent


class CausalPoset:
    def __init__(self):
        self.events = {}
        self.edges = defaultdict(set)

    def add_event(self, event: CausalEvent):
        if event.event_id in self.events:
            raise ValueError("Duplicate event ID")

        self.events[event.event_id] = event

    def add_relation(self, source: str, target: str):
        if source not in self.events or target not in self.events:
            raise KeyError("Unknown event")

        if source == target or self.reachable(target, source):
            raise ValueError("Relation would create a cycle")

        self.edges[source].add(target)

    def successors(self, event_id):
        return frozenset(self.edges[event_id])

    def predecessors(self, event_id):
        if event_id not in self.events:
            raise KeyError("Unknown event")

        return frozenset(
            source
            for source, targets in self.edges.items()
            if event_id in targets
        )

    def reachable(self, source, target):
        if source not in self.events or target not in self.events:
            return False

        queue = deque(self.edges[source])
        visited = set()

        while queue:
            current = queue.popleft()

            if current == target:
                return True

            if current in visited:
                continue

            visited.add(current)
            queue.extend(self.edges[current] - visited)

        return False

    def ancestors(self, event_id):
        if event_id not in self.events:
            raise KeyError("Unknown event")

        return frozenset(
            node
            for node in self.events
            if node != event_id and self.reachable(node, event_id)
        )

    def descendants(self, event_id):
        if event_id not in self.events:
            raise KeyError("Unknown event")

        return frozenset(
            node
            for node in self.events
            if node != event_id and self.reachable(event_id, node)
        )

    def comparable(self, first, second):
        return (
            self.reachable(first, second)
            or self.reachable(second, first)
        )

    def topological_order(self):
        indegree = {node: 0 for node in self.events}

        for targets in self.edges.values():
            for target in targets:
                indegree[target] += 1

        queue = deque(
            node
            for node, degree in indegree.items()
            if degree == 0
        )

        result = []

        while queue:
            node = queue.popleft()
            result.append(node)

            for target in self.edges[node]:
                indegree[target] -= 1

                if indegree[target] == 0:
                    queue.append(target)

        if len(result) != len(self.events):
            raise ValueError("Graph contains a cycle")

        return tuple(result)

    def transitive_reduction(self):
        """Return the minimal edge set preserving reachability."""
        reduced = set()

        for source, targets in self.edges.items():
            for target in tuple(targets):
                self.edges[source].remove(target)

                if not self.reachable(source, target):
                    reduced.add((source, target))

                self.edges[source].add(target)

        return frozenset(reduced)

    def transitive_closure(self):
        """Return all indirectly and directly reachable pairs."""
        return frozenset(
            (source, target)
            for source in self.events
            for target in self.events
            if source != target and self.reachable(source, target)
        )
