"""Bounded FIFO recorder for completed fingerprints."""
from __future__ import annotations
from collections import OrderedDict
from datetime import datetime, timezone
import uuid
from .clade import clade_hash
from .contracts import Fingerprint, StirpesRecord
from .fingerprint import class_hash

MAX_LEAF_SET_SIZE = 2000

class StirpesRecorder:
    def __init__(self, max_leaf_set_size=MAX_LEAF_SET_SIZE, store=None):
        if not isinstance(max_leaf_set_size, int) or max_leaf_set_size < 1:
            raise ValueError("max_leaf_set_size must be a positive integer")
        self.max_leaf_set_size = max_leaf_set_size
        self.store = store
        self._records = OrderedDict()

    def record(self, fingerprint: Fingerprint, session_id="default", payload=None, clade_members=None):
        digest = class_hash(fingerprint)
        members = set(clade_members or ())
        members.add(digest)
        clade = clade_hash(members)
        record = StirpesRecord(
            record_id=uuid.uuid4().hex,
            session_id=str(session_id),
            class_hash=digest,
            clade_hash=clade,
            fingerprint=fingerprint,
            created_at=datetime.now(timezone.utc).isoformat(),
            payload=dict(payload or {}),
        )
        self._records[record.record_id] = record
        while len(self._records) > self.max_leaf_set_size:
            self._records.popitem(last=False)
        if self.store is not None:
            self.store.append(record)
        return record

    def records(self):
        return tuple(self._records.values())

    def clade_census(self):
        from .clade import clade_census
        return clade_census(self._records.values())
