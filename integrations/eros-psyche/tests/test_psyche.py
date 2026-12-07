from sovereign_eros_psyche.contracts import EvidenceBundle, EvidenceRecord, Hypothesis, ScopeProfile
from sovereign_eros_psyche.psyche import Psyche


class Generator:
    def generate(self, domain, evidence, llm_view, transformer_view):
        return (Hypothesis("h1", "repeat pattern", "Pattern X recurs", "Two observed records",
                           ("r1",), "Replay the task", "Pattern X repeats"),)


def bundle():
    rows = tuple(EvidenceRecord(f"r{i}", f"s{i}", f"c{i}", "t", "test", ()) for i in range(1, 4))
    return EvidenceBundle("task", "domain", "context", "hash", 1, ("daemon",), rows, {}, ())


def test_sisters_receive_independently_scoped_views():
    llm = ScopeProfile("llm-scope", "llm", "LLM", "instructions", allowed_sessions=("s1",))
    transformer = ScopeProfile("transformer-scope", "transformer", "Transformer", "instructions", allowed_sessions=("s2",))
    psyche = Psyche(Generator())
    llm_view, transformer_view = psyche.sisters(bundle(), llm, transformer)
    assert [r.record_id for r in llm_view.evidence.records] == ["r1"]
    assert [r.record_id for r in transformer_view.evidence.records] == ["r2"]
    assert len(psyche.form_hypotheses("continuous_improvement", bundle(), llm_view, transformer_view)) == 1


def test_hypothesis_cannot_reference_out_of_scope_evidence():
    class BadGenerator:
        def generate(self, *args):
            return (Hypothesis("h1", "bad", "bad", "bad", ("r3",), "test", "result"),)
    llm = ScopeProfile("llm-scope", "llm", "LLM", "instructions", allowed_sessions=("s1",))
    transformer = ScopeProfile("transformer-scope", "transformer", "Transformer", "instructions", allowed_sessions=("s2",))
    psyche = Psyche(BadGenerator())
    views = psyche.sisters(bundle(), llm, transformer)
    try:
        psyche.form_hypotheses("continuous_improvement", bundle(), *views)
    except ValueError:
        pass
    else:
        raise AssertionError("out-of-scope evidence reference must fail")


def test_each_sister_gets_a_stirpes_similarity_tree_for_its_scope():
    from sovereign_stirpes import Fingerprint
    rows = (
        EvidenceRecord("r1", "s1", "c1", "t1", "test", (), fingerprint=Fingerprint(ranking=("a",), survivor_set=("a",))),
        EvidenceRecord("r2", "s2", "c2", "t2", "test", (), fingerprint=Fingerprint(ranking=("b",), survivor_set=("b",))),
    )
    source = EvidenceBundle("task", "domain", "context", "hash", 1, ("daemon",), rows, {}, ())
    llm = ScopeProfile("llm-scope", "llm", "LLM", "instructions")
    transformer = ScopeProfile("transformer-scope", "transformer", "Transformer", "instructions")
    llm_view, transformer_view = Psyche(Generator()).sisters(source, llm, transformer)
    assert llm_view.evidence.lineage_tree["tree_kind"] == "fingerprint_similarity_guide_tree"
    assert llm_view.evidence.lineage_tree["method"] == "upgma"
    assert transformer_view.evidence.lineage_tree["included_clades"] == ["c1", "c2"]
