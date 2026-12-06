"""Sovereign Transformer: optional ontology-aware transformer primitives."""
from .core import Tensor, TransformerConfig, CompactGraphTransformer, HTTPInferenceProvider, ExternalInferenceError
from .ontology_math import OntologyFSM, Transition, graph_attention_bias, graph_laplacian, laplacian_positional_encodings, shortest_path_distances, cosine_similarity, personalized_pagerank, khop_subgraph, retrieve_graph_context
from .bridge import TransformerProposal, AuthorizedActionEvent, CausalObservationBridge, CausalVerificationRecord, accept_proposals, to_atom_tuples, verify_causal_transition
__version__="0.1.0"
__all__=["Tensor","TransformerConfig","CompactGraphTransformer","HTTPInferenceProvider","ExternalInferenceError","OntologyFSM","Transition","graph_attention_bias","graph_laplacian","laplacian_positional_encodings","shortest_path_distances","cosine_similarity","personalized_pagerank","khop_subgraph","retrieve_graph_context","TransformerProposal","AuthorizedActionEvent","CausalObservationBridge","CausalVerificationRecord","accept_proposals","to_atom_tuples","verify_causal_transition"]
