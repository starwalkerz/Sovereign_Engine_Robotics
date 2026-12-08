# Sovereign External Agent Platform Adapters — patch bundle

This bundle adds two sibling optional adapters under `integrations/`:

- `chatwoot-service/` — standard-library HTTP wrapper for an independently operated Chatwoot deployment.
- `livekit-service/` — standard-library HTTP/Twirp wrapper for an independently operated LiveKit Server deployment.

Both workers implement the exact existing external-process-bridge protocol v1. Neither changes Sovereign kernel code or the bridge. Neither includes upstream runtime source or SDK dependencies. Each package is separately installable and has its own MIT license, README and tests.

## Apply

Extract `chatwoot-service/` and `livekit-service/` into the repository's existing `integrations/` directory. Do not replace or move `external-process-bridge/`.

## Verify

From each adapter directory:

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

No live Chatwoot or LiveKit service is contacted by these tests.
