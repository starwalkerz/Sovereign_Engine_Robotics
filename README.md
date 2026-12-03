# Sovereign Engine Robotics

**A deterministic execution architecture with bounded intelligence and an optional robotics layer.**

Sovereign Engine separates probabilistic interpretation from deterministic authority. Language models and domain skills may interpret requests and propose structured actions; the execution kernel validates, authorizes, dispatches and records permitted operations. Robotics and ontology reasoning are optional sibling subsystems, not authorities that bypass the kernel.

> Intelligence may propose an action. Deterministic software and independently supervised safety systems decide what may execute.

The repository is an alpha implementation. This README distinguishes implemented code from instruction packages, simulation-only demonstrations and work that remains unimplemented.

## Contents

- [Architecture](#architecture)
- [Repository components](#repository-components)
- [Installation](#installation)
- [Quick starts](#quick-starts)
- [Domain skills](#domain-skills)
- [Robotics architecture](#robotics-architecture)
- [KAIROS and temporal cycles](#kairos-and-temporal-cycles)
- [Reasoning and ontology subsystem](#reasoning-and-ontology-subsystem)
- [Configuration and operating boundaries](#configuration-and-operating-boundaries)
- [Testing and verification](#testing-and-verification)
- [Current limitations and release gates](#current-limitations-and-release-gates)
- [Documentation map](#documentation-map)
- [License](#license)

## Architecture

The system is organized around a deterministic execution boundary:

```text
User / external request
        |
        v
Input and language handling
        |
        v
Domain-skill discovery and context
        |
        v
Optional intelligence provider
        |  structured proposal only
        v
Proposal and contract validation
        |
        v
Deterministic planning
        |
        v
Policy and capability authorization
        |
        v
Controlled dispatcher / handlers
        |
        +----> Persistence, journal and recovery
        |
        v
Validated execution outcome
```

A model response, skill instruction, ontology proposal or external service response is not itself an authorization. The kernel retains control of state transitions, permissions, capability resolution, validation and execution records.

The robotics package adds hardware-independent temporal, sensor, actuator-contract, software-interlock and simulation components. The reasoning package adds a bounded deterministic ontology/rule engine and a supervisory reasoning cycle. Neither package replaces the kernel.

## Repository components

| Path | Responsibility | Status |
|---|---|---|
| `sovereign/` | General-purpose deterministic kernel, harness, planning, authorization, language handling, skills, providers, runtime and persistence | Existing core implementation |
| `sovereign_robotics/` | Robotics temporal primitives, KAIROS telemetry analysis, sensor/actuator contracts, software safety validation and planar-arm simulation | Implemented alpha modules; no production hardware drivers |
| `sovereign_reasoning/` | Portable ontology model, positive-rule inference, finite class-expression evaluation, provenance, validation, meta-reasoning and KAIROS scheduling adapter | Implemented bounded subsystem; not a complete OWL reasoner |
| `skills/` | General/business Agent Skills instruction definitions | Repository-level skill assets |
| `robotics/skills/` | Eight robotics Agent Skills instruction definitions | Repository-level skill bundle; not Python hardware implementations |
| `tests/` | Kernel, language, model, skills and robotics tests | Automated test suite |
| `docs/robotics/` | Robotics temporal, interface/safety, simulation and project-status documentation | Design and status documentation |
| `ARCHITECTURE.md` | Broader system architecture | Architecture document |
| `THREAT_MODEL.md` | Security and trust-boundary considerations | Threat-model document |

The general `skills/` directory and the robotics-specific `robotics/skills/` directory serve different domains. The robotics skill definitions are loaded explicitly through the existing skill infrastructure; they do not create a second registry or runtime.

## Installation

### Requirements

- Python 3.11 or newer.
- No mandatory third-party runtime dependencies are declared by the root project.
- Optional development and ontology interoperability dependencies are installed separately.

### Clone and install

```bash
git clone https://github.com/starwalkerz/Sovereign_Engine_Robotics.git
cd Sovereign_Engine_Robotics

python -m venv .venv
```

Activate the environment:

```bash
# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install the project in editable mode:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

Install development tools and test dependencies:

```bash
python -m pip install -e ".[dev]"
```

Install optional OWL/RDF interoperability libraries for the reasoning subsystem:

```bash
python -m pip install -e ".[reasoning-ontology]"
```

The root `pyproject.toml` declares the `dev` and `reasoning-ontology` extras. The ontology extra installs OWLAPY and RDFLib; neither is required by the native reasoning engine. Ollama is an external optional service, not a Python installation dependency.

### Install the reasoning package independently

The reasoning subsystem is designed to be portable and can be installed from its own directory:

```bash
python -m pip install -e ./sovereign_reasoning
```

Optional ontology interoperability and development dependencies can be installed independently:

```bash
python -m pip install -e "./sovereign_reasoning[ontology]"
python -m pip install -e "./sovereign_reasoning[dev]"
```

See [`sovereign_reasoning/README.md`](sovereign_reasoning/README.md) for its standalone usage and formal scope.

### Packaging caveats

Packaging is not yet a release-verified path. The root `pyproject.toml` configures wheel inclusion for the Python packages, including `sovereign_reasoning`, but the wheel and source distribution have not yet been built and installed in a clean environment.

The robotics skill definitions under `robotics/skills/` are repository assets and are not currently listed in the root source-distribution or wheel include configuration. Their discovery and loading are tested from a repository checkout; do not assume they are present in an installed wheel or sdist.

The root project also declares a `sovereign` console-script entry point targeting `sovereign.cli.main:main`. That target is not present in the current source tree. Do not rely on a `sovereign` shell command until the entry point is implemented or the metadata is corrected and verified. Use the Python APIs and examples below.

## Quick starts

### Deterministic planar-arm simulation

This example runs without ROS 2, Gazebo, MuJoCo, a GPU, an LLM provider or physical hardware:

```python
from sovereign_robotics.simulation import (
    SimulatedPlanarArm,
    execute_pick_and_place,
)

arm = SimulatedPlanarArm(upper_link=1.0, forearm_link=1.0)
result = execute_pick_and_place(
    arm,
    pick=(1.0, 1.0),
    place=(0.0, 2.0),
)

assert result.completed
print(result)
```

The demonstrator exercises two-link forward/inverse kinematics, velocity-limited simulated feedback, validated commands, a binary gripper state and a deterministic pick-and-place sequence. It is a software demonstrator, not a physics engine or digital twin. See [`docs/robotics/PLANAR_ARM_SIMULATION.md`](docs/robotics/PLANAR_ARM_SIMULATION.md).

### Robotics skill discovery

From the repository root:

```python
from pathlib import Path

from sovereign.skills import SkillLoader, SkillRegistry

registry = SkillRegistry()
registry.discover(Path("robotics") / "skills")

loader = SkillLoader()
manifest = registry.require("environment-surveyor")
skill = loader.load(manifest)

print(skill.instructions)
```

Discovery is explicit. To construct a context, use the exact domain declared by the selected skill's manifest:

```python
from sovereign.skills import SkillContext

context = SkillContext.create(
    skill=skill,
    user_input="Survey the work area.",
    language="en",
    domain=manifest.metadata["domain"],
    data={},
)
```

Skill definitions provide instructions and constraints. They do not implement hardware drivers, grant permissions or authorize physical execution. See [`robotics/README.md`](robotics/README.md).

### Native ontology and rule reasoning

The reasoning subsystem can be used without OWLAPY or RDFLib:

```python
from sovereign_reasoning import Ontology, Rule, ReasoningEngine
from sovereign_reasoning.core import Atom

ot = Ontology("urn:example:family")
ot.add_fact("parent", "alice", "bob")
ot.add_fact("parent", "bob", "cara")
ot.add_rule(
    Rule(
        "parent_is_ancestor",
        (Atom("parent", ("?x", "?y")),),
        Atom("ancestor", ("?x", "?y")),
    )
)
ot.add_rule(
    Rule(
        "ancestor_transitive",
        (
            Atom("ancestor", ("?x", "?y")),
            Atom("parent", ("?y", "?z")),
        ),
        Atom("ancestor", ("?x", "?z")),
    )
)

result = ReasoningEngine().run(ot)
for fact in sorted(result.facts):
    print(fact)
print("Converged:", result.converged)
```

Run the complete example with:

```bash
PYTHONPATH=sovereign_reasoning/src python sovereign_reasoning/examples/family_rules.py
```

The native reasoner is a bounded positive-rule engine with finite-interpretation class-expression evaluation. It is not a complete OWL 2 DL implementation and does not claim complete OWL 2 RL conformance. See [`sovereign_reasoning/README.md`](sovereign_reasoning/README.md) and [`sovereign_reasoning/ARCHITECTURE.md`](sovereign_reasoning/ARCHITECTURE.md).

## Domain skills

Skills are Agent Skills-compatible instruction packages with YAML frontmatter and domain-specific instructions. The current robotics bundle contains eight definitions:

| Skill | Purpose | Implementation boundary |
|---|---|---|
| `environment-surveyor` | Builds an evidence-based representation of an observed environment | Instruction definition only |
| `skill-learner` | Drafts candidate reusable skills from demonstrations and evidence | Instruction definition only |
| `skill-refiner` | Proposes evidence-based improvements to existing skills | Instruction definition only |
| `skill-composer` | Proposes workflows from compatible skills and exposes dependencies/conflicts | Instruction definition only |
| `item-sorter` | Describes item classification and sorting workflows | Instruction definition only |
| `pcb-assembler` | Describes controlled PCB assembly planning and verification | Instruction definition only |
| `image-generator` | Describes a provider-neutral visual-generation workflow | Instruction definition only |
| `3d-print-generator` | Describes model preparation and manufacturing preparation | Instruction definition only |

Each definition has a unique `robotics.*` domain. The existing manifest parser, registry, loader, resolver, context and proposal-validation interfaces are reused. The skill files do not supply CAD integrations, printer drivers, PCB machine interfaces, manipulation code or hardware adapters.

The intended lifecycle is discovery, validation, review/approval, registration, composition, kernel authorization, controlled execution and evidence-based refinement. Learning, refining or composing a skill never authorizes its execution.

## Robotics architecture

The optional `sovereign_robotics` package currently contains:

| Package | Implemented responsibility |
|---|---|
| `cycles/` | Cycle definitions and observations, phase arithmetic, coupling, synchronization rules and in-memory coordination |
| `kairos/` | Telemetry buffers, encoder-derived phase estimation, phase-conditioned residual analysis and anomaly classification |
| `sensors/` | Hardware-independent sensor contracts, normalization and registry |
| `actuators/` | Joint limits, immutable command/feedback contracts and registry |
| `safety/` | Software interlock state and fail-closed actuator command validation |
| `simulation/` | Two-link planar kinematics, velocity-limited arm simulation, KAIROS observation bridge and deterministic pick-and-place |

The package is optional and has no mandatory ROS 2, simulator, GPU, model-provider or physical-hardware dependency. Importing it does not initialize hardware.

### Physical safety boundary

The software safety layer is defense in depth, not a safety-rated control system. The repository does not currently include production sensor drivers, production actuator drivers, a separately supervised physical command gateway, safety PLC integration, certified emergency-stop circuits, watchdog hardware or safe-torque-off integration.

A physical deployment requires independent drive-level limits, watchdogs, emergency-stop and protective systems, risk assessment, calibrated sensing and validation under applicable machinery standards. Loss or failure of Python, KAIROS or an LLM must not disable the independent hardware safety path.

## KAIROS and temporal cycles

The robotics temporal foundation separates nominal cycle definitions from measured observations. It provides deterministic phase arithmetic, cycle coupling, synchronization evaluation and an in-memory coordinator. Timestamps supplied to a coordinator must use the same monotonic clock domain; they are not Unix timestamps.

The KAIROS analysis layer consumes telemetry and reports estimated phase, residuals and anomaly classifications. It does not schedule hard-real-time control, train baselines automatically, stop motors, authorize motion or command actuators. Baseline profiles are supplied explicitly and require their own provenance and qualification.

The reasoning subsystem also exposes a host-driven twin-cycle scheduling adapter. Its reasoning and meta-reasoning rates are due-time checks driven by a host-supplied monotonic timestamp. It does not create threads or timers and makes no hard-real-time guarantee. This adapter is independent of the robotics package; a host may coordinate it with KAIROS if desired.

See [`docs/robotics/TEMPORAL_FOUNDATION.md`](docs/robotics/TEMPORAL_FOUNDATION.md) and [`docs/robotics/PROJECT_STATUS.md`](docs/robotics/PROJECT_STATUS.md).

## Reasoning and ontology subsystem

`sovereign_reasoning/` is a portable sibling package. Its native core has no runtime dependencies and does not modify or import the execution kernel. It contains:

- Immutable facts and named positive rules.
- Deterministic forward chaining to a least fixpoint, subject to configured bounds.
- Derivation provenance recording rules and premises.
- A finite-interpretation evaluator for a selected class-expression subset: named classes, intersection, union, complement, existential restrictions and universal restrictions.
- Explicit validation and contradiction checks within the implemented fact model.
- A reasoning cycle and a supervisory meta-reasoning cycle.
- A host-driven KAIROS scheduling adapter.
- Provider-neutral LLM ontology proposals that require explicit approval before mutation.
- Optional OWLAPY/RDFLib interoperability boundaries.

### Formal scope and limitations

The rule engine is a bounded Datalog-style positive-rule subset. It is monotonic: negation-as-failure, non-monotonic revision and rule deletion are not implemented. Class-expression evaluation uses an explicitly supplied finite interpretation. The subsystem does not implement full Description Logic tableaux, is not a complete OWL 2 DL reasoner and does not claim complete OWL 2 RL conformance.

The finite evaluator's closed finite-domain set semantics must not be confused with the open-world semantics of OWL. In an open-world integration, absence of a fact is not evidence that the fact is false. Installing OWLAPY/RDFLib provides interoperability libraries; it does not silently upgrade the native reasoner to complete OWL reasoning.

LLM output is treated as a candidate proposal, not an asserted fact. Approval and ontology version management remain host-application responsibilities. Meta-reasoning reports convergence and review recommendations; it does not silently rewrite the ontology or grant authority.

For independent installation, API details, examples and the formal boundary, see [`sovereign_reasoning/README.md`](sovereign_reasoning/README.md).

## Configuration and operating boundaries

The intended operating model is provider-independent:

- The deterministic kernel must initialize without an LLM provider.
- Model-dependent operations must report an explicit unavailable state when no provider is configured or a provider is unreachable.
- The runtime must not silently substitute another model or fabricate model output.
- External integrations remain disabled until configured, registered and authorized.
- Secrets belong in operator-controlled configuration, not source files, prompts, skills or execution records.
- External service responses are untrusted until validated.
- Persistence and recovery must preserve uncertainty when an external outcome cannot be established.

Ollama is a supported direction for self-hosted model inference. Install and configure it separately if model-assisted interpretation is required. For example:

```bash
ollama pull qwen3.5:9b
```

This is an example model choice, not a required dependency or a guarantee that the model is installed, available or qualified for a particular workload. Model and language performance should be evaluated on task-specific data and the target hardware.

## Testing and verification

Run the complete test suite from the repository root:

```bash
python -m pytest -q
```

Run focused suites:

```bash
python -m pytest tests/robotics -q
python -m pytest tests/skills -q
python -m pytest sovereign_reasoning/tests -q
```

Compile the source trees:

```bash
python -m compileall -q sovereign sovereign_robotics sovereign_reasoning/src robotics tests
```

The latest local integrated checkpoint was verified as follows:

| Check | Result |
|---|---:|
| Complete test suite | **295 passed** |
| Python compilation | Passed |
| Standalone family-rule example | Passed; converged with three derived facts |
| Robotics-only test suite | 58 passed in the prior robotics verification record |
| Robotics skill bundle integration | 8 definitions discovered, validated and loaded in the integration tests |
| Ruff | Not verified in this checkpoint |
| mypy | Not verified in this checkpoint |
| Wheel and sdist build | Not verified |
| Clean-environment install | Not verified |
| Physical hardware / hardware-in-the-loop | Not performed |

The 295-test result is a local result for the integrated working checkpoint. Re-run the commands after any source change. Passing unit tests do not establish production readiness, hardware safety or successful package distribution.

## Current limitations and release gates

The following are not complete production capabilities:

1. Production sensor and actuator drivers and a separately supervised physical command gateway.
2. Safety-rated emergency-stop, safety PLC, watchdog, safe-torque-off and protective hardware integration.
3. Collision checking, trajectory optimization, dynamic stability, contact-force modelling and general robot dynamics.
4. General coordinate transforms and cross-sensor clock synchronization.
5. Automatic KAIROS baseline training, qualification and adaptation.
6. Hardware-in-the-loop and physical robot acceptance testing.
7. Complete OWL 2 DL or OWL 2 RL reasoning conformance, non-monotonic reasoning and independently checkable proof certificates.
8. Verified wheel/sdist packaging, clean-environment installation and inclusion of the robotics skill assets in distributions.
9. Correction or implementation of the currently declared console-script target.
10. Full static-analysis and release-CI verification.

The current planar arm is a deterministic integration demonstrator, not a physics engine or digital twin. No simulation result establishes that a corresponding physical action is safe or feasible.

## Documentation map

- [`ARCHITECTURE.md`](ARCHITECTURE.md) — system architecture.
- [`THREAT_MODEL.md`](THREAT_MODEL.md) — security boundaries and threat considerations.
- [`robotics/README.md`](robotics/README.md) — robotics skill bundle usage and loading.
- [`docs/robotics/TEMPORAL_FOUNDATION.md`](docs/robotics/TEMPORAL_FOUNDATION.md) — temporal primitives, phase and KAIROS analysis boundaries.
- [`docs/robotics/INTERFACES_AND_SAFETY.md`](docs/robotics/INTERFACES_AND_SAFETY.md) — sensor, actuator and software safety contracts.
- [`docs/robotics/PLANAR_ARM_SIMULATION.md`](docs/robotics/PLANAR_ARM_SIMULATION.md) — simulation example and limitations.
- [`docs/robotics/PROJECT_STATUS.md`](docs/robotics/PROJECT_STATUS.md) — detailed robotics checkpoint status and handover.
- [`sovereign_reasoning/README.md`](sovereign_reasoning/README.md) — reasoning subsystem installation, API example and formal scope.
- [`sovereign_reasoning/ARCHITECTURE.md`](sovereign_reasoning/ARCHITECTURE.md) — reasoning-cycle, meta-cycle and scheduling design.

## License

The repository is released under the MIT License. See [`LICENSE`](LICENSE) for the full text. Optional third-party dependencies retain their own licenses; review the resolved dependency tree before redistribution.

**Repository:** [starwalkerz/Sovereign_Engine_Robotics](https://github.com/starwalkerz/Sovereign_Engine_Robotics)
