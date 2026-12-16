
# AB Pedagogy Service

A thin external-service adapter for Sovereign Engine Robotics.

## Responsibility

This integration forwards requests to an independently hosted
Cognitive Instruction Engine and returns its responses.

It does not implement:

- Ausbildung
- Bildung
- Cognitive instruction
- Curriculum generation
- Pedagogical reasoning
- Learning evaluation

Those responsibilities belong exclusively to the external service.

## Configuration

Set:

    AB_PEDAGOGY_SERVICE_URL=https://your-service.example
    AB_PEDAGOGY_SERVICE_TOKEN=your-token

Optional:

    AB_PEDAGOGY_SERVICE_TIMEOUT=30

## Installation

    pip install .

## Usage

    from ab_pedagogy_service import (
        ServiceClient,
        ServiceConfig,
    )

    client = ServiceClient(
        ServiceConfig.from_env()
    )

    result = client.post_json(
        "/your-actual-api-endpoint",
        {
            "your": "request"
        }
    )

The endpoint and payload must follow the Cognitive
Instruction Engine's published API contract.

## Architecture

Sovereign Robotics
        |
        v
AB Pedagogy Service
        |
        | HTTPS / JSON
        v
External Cognitive Instruction Engine
        |
        v
Response
        |
        v
Sovereign Robotics

The adapter has no decision authority.

Sovereign retains responsibility for execution,
safety, policy enforcement and acceptance of results.

## Dependencies

Python standard library at runtime.
No mandatory third-party runtime dependencies.
