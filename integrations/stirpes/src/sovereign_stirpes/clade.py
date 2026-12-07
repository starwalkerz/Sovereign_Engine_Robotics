"""Order-invariant clade identity helpers."""
import hashlib

def clade_hash(class_hashes):
    members = sorted(set(map(str, class_hashes)))
    if any(len(member) != 64 or any(c not in "0123456789abcdef" for c in member.lower()) for member in members):
        raise ValueError("clade members must be SHA-256 hexadecimal class hashes")
    return hashlib.sha256("".join(members).encode("ascii")).hexdigest()

def clade_census(records):
    counts = {}
    for record in records:
        counts[record.clade_hash] = counts.get(record.clade_hash, 0) + 1
    return dict(sorted(counts.items()))
