
"""Domain adapter contracts."""

from typing import Protocol, Iterable

from .events import CausalEvent


class EventAdapter(Protocol):
    def events(self) -> Iterable[CausalEvent]:
        ...

    def precedes(self, first: CausalEvent,
                 second: CausalEvent) -> bool:
        ...

    def causal_evidence(self, first: CausalEvent,
                        second: CausalEvent) -> Iterable[str]:
        ...


def build_poset(adapter):
    from .poset import CausalPoset

    events = tuple(adapter.events())
    poset = CausalPoset()

    for event in events:
        poset.add_event(event)

    for first in events:
        for second in events:
            if first.event_id == second.event_id:
                continue

            if adapter.precedes(first, second):
                poset.add_relation(
                    first.event_id,
                    second.event_id,
                )

    return poset
