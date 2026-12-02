# Sovereign Engine Robotics

**A deterministic robotics architecture with bounded, self-hosted intelligence.**

Sovereign Engine Robotics extends the Sovereign deterministic execution kernel into physical systems. It keeps task interpretation, authorization, temporal coordination, physical safety and hardware execution in separate, auditable layers. The original `sovereign` package remains the general-purpose execution kernel; `sovereign_robotics` is its optional robotics sibling.

Its central design principle is simple:

> Intelligence may interpret a request and propose an action. The deterministic runtime decides whether that action is valid, authorized, executable, and complete.

The system combines a deterministic execution kernel with pluggable intelligence, domain skills, structured planning, controlled integrations, and persistent execution records.

The robotics extension is being developed incrementally. Its initial temporal foundation has no mandatory ROS 2, simulator, GPU or model-provider dependency. See [the temporal foundation design](docs/robotics/TEMPORAL_FOUNDATION.md).
The current sensor, actuator and software safety contracts are documented in [Robotics Interfaces and Safety](docs/robotics/INTERFACES_AND_SAFETY.md). These contracts do not replace safety-rated hardware.

The repository now includes a dependency-free two-joint planar-arm demonstrator with forward/inverse kinematics, velocity-limited simulated feedback, validated commands, KAIROS joint-phase observation and a deterministic pick-and-place task. See [the planar arm simulation guide](docs/robotics/PLANAR_ARM_SIMULATION.md) and [the current project status](docs/robotics/PROJECT_STATUS.md).

The objective is not to build another autonomous agent that delegates its authority to an LLM. It is to build an execution system in which probabilistic intelligence operates within explicit, verifiable boundaries.

---

## Core principles

### 1. Deterministic authority

The execution kernel owns:

- Application state and state transitions.
- Action registration and resolution.
- Permission and capability enforcement.
- Input and output validation.
- Execution plans and their lifecycle.
- Reservation and idempotency controls.
- Persistence and execution records.
- Final execution outcomes.

A model cannot directly modify these components or independently declare an operation successful.

### 2. Bounded intelligence

Language models are interpreters, not state authorities.

A model can:

- Interpret natural-language requests.
- Extract structured information.
- Identify user intent.
- Resolve linguistic ambiguity.
- Apply domain-specific instructions.
- Propose a structured action.
- Generate customer-facing language.

A model cannot independently:

- Execute a transaction.
- Change application state.
- Grant permissions.
- Bypass policy.
- Confirm an external booking.
- Invent an execution result.
- Override the deterministic runtime.

This separation allows intelligence providers to be replaced without redesigning the execution kernel.

### 3. Explicit capabilities

External operations are exposed through registered capabilities and controlled handlers.

The model proposes an action identifier and arguments. The runtime resolves the action against its registered capabilities, validates the proposal, checks authorization, and controls execution.

An instruction in a skill or a model-generated response never constitutes permission to execute an operation.

### 4. Replaceable components

Sovereign is designed around independent subsystems:

- Execution and planning.
- Intelligence providers.
- Domain skills.
- Language handling.
- Persistence.
- External integrations.
- Evaluation and verification.

These components should be replaceable without compromising the authority boundaries of the kernel.

---

## Architecture

```text
                    USER / EXTERNAL REQUEST
                              |
                              v
                    INPUT NORMALIZATION
                              |
                              v
                    LANGUAGE RESOLUTION
                              |
                              v
                     DOMAIN SKILL RESOLUTION
                              |
                              v
                 OPTIONAL INTELLIGENCE LAYER
                  (e.g. configured Ollama)
                              |
                    +---------+---------+
                    |                   |
                    v                   v
             STRUCTURED PROPOSAL   PROVIDER ABSENT
                    |                   |
                    |             EXPLICIT UNAVAILABLE
                    |                   |
                    +---------+---------+
                              |
                              v
                    PROPOSAL VALIDATION
                              |
                              v
                    DETERMINISTIC PLANNER
                              |
                              v
                POLICY / CAPABILITY CHECKS
                              |
                              v
                  EXECUTION DISPATCHER
                              |
                  +-----------+-----------+
                  |                       |
                  v                       v
            EXTERNAL HANDLERS        PERSISTENCE
                  |                       |
                  v                       v
             RESULT VALIDATION     EXECUTION JOURNAL
                  |                       |
                  +-----------+-----------+
                              |
                              v
                    DETERMINISTIC OUTCOME
```

The intelligence layer is replaceable. The deterministic execution boundary is not.

### Architectural layers

| Layer | Responsibility |
|---|---|
| Input | Receive and preserve the original request |
| Language | Normalize text and resolve language |
| Skills | Supply domain-specific instructions |
| Intelligence | Interpret requests and propose structured actions |
| Validation | Reject malformed or unauthorized proposals |
| Planning | Construct and validate execution plans |
| Policy | Enforce capabilities and execution constraints |
| Dispatcher | Resolve and execute authorized actions |
| Persistence | Record execution state and support recovery |
| Evaluation | Measure model and workflow performance |

---

## Intelligence providers

Sovereign is designed to support self-hosted language models through [Ollama](https://ollama.com/).

This allows organizations to operate local inference infrastructure rather than making their execution architecture dependent on a proprietary hosted model.

The model provider is an implementation detail of the intelligence layer.


## Operational independence and configuration

Sovereign must remain operational without configured intelligence providers or external integrations.

The deterministic execution kernel is the mandatory system foundation. Intelligence providers and external services are optional extensions.

### Core operating requirements

The core engine must be capable of:

- Starting without an LLM provider.
- Loading its runtime configuration.
- Discovering and validating installed domain skills.
- Initializing deterministic planning and execution components.
- Initializing persistence and recovery components.
- Running workflows that do not require probabilistic interpretation.
- Reporting subsystem availability and configuration status.

The absence of provider credentials, endpoints, or locally installed models must not prevent core initialization.

### Optional intelligence providers

Model providers are configured by the operator during deployment or setup.

The repository must not require users to supply provider credentials during installation, contain hard-coded credentials, or assume that a particular inference endpoint is available.

Provider configuration must support:

- User-supplied endpoints.
- User-supplied credentials where required.
- Explicit model selection.
- Provider availability checks.
- Configuration validation.
- Clear operational status reporting.

When no provider is configured, model-dependent operations must return an explicit unavailable result.

They must not:

- Crash the core runtime.
- Silently substitute another model.
- Fabricate model-generated interpretations.
- Treat an unavailable provider as a successful operation.
- Change execution policy to compensate for missing intelligence.

A provider becoming unavailable must not invalidate previously persisted execution records or compromise deterministic recovery.

### Optional external integrations

External integrations must follow a separate configuration and authorization process.

By default, external actions remain disabled until:

1. The relevant integration has been configured.
2. Required credentials or connection details have been supplied.
3. The relevant capability has been explicitly registered.
4. The necessary permissions have been granted.
5. The operation has passed deterministic validation and authorization.

Missing integrations must produce explicit unavailable or disabled states rather than uncontrolled exceptions.

No external action may be enabled merely because a model, skill, or user request proposes it.

### Configuration ownership

The operator owns provider and integration configuration.

The repository supplies configuration schemas, validation, initialization logic, and documented setup procedures. It must not embed deployment-specific credentials or require a particular provider to operate the core engine.

Secrets must remain outside source-controlled files, skill instructions, model prompts, and execution records.

### Operational modes

Sovereign should distinguish three operational conditions:

| Subsystem | Without configuration | With configuration |
|---|---|---|
| Deterministic kernel | Operational | Operational |
| Persistence | Operational if dependencies are available | Operational |
| Skills | Load and validate locally | Load and validate locally |
| Intelligence | Explicitly unavailable | Available subject to provider health |
| External integrations | Disabled | Available subject to authorization |
| Deterministic workflows | Operational | Operational |
| Model-dependent workflows | Explicitly unavailable | Operational subject to validation |

The absence of optional services is a supported operating condition, not an initialization failure.


### Model responsibilities

Models may be selected according to:

- Language capability.
- Task-specific evaluation.
- Structured-output reliability.
- Context requirements.
- Inference latency.
- Memory consumption.
- Hardware availability.

The system should not assume that one model is optimal for every language or domain.

A larger model is not automatically a better operational model. Selection should be based on measured performance against the application's own evaluation datasets.

### Model routing

The intended routing architecture evaluates models by language and task.

For example:

| Task | Evaluation dimension |
|---|---|
| Customer-service interpretation | Intent and request understanding |
| E-commerce assistance | Product and order information extraction |
| Travel reservations | Date, location and guest extraction |
| Booking and bid inquiries | Commercial requirements and structured inquiry extraction |
| Translation | Semantic preservation and terminology |
| Response generation | Accuracy, clarity and language quality |

Model-generated proposals must pass the same deterministic validation and authorization process regardless of the model selected.

---

## Multilingual architecture

Language handling is independent of domain logic and model-provider implementation.

Initial supported languages:

| Language | Identifier |
|---|---|
| Finnish | `fi-FI` |
| Swedish | `sv-SE` |
| English | `en` |
| Kiswahili | `sw` |

The language subsystem is designed around several principles:

- Preserve the original user input.
- Use Unicode NFC normalization for a separate normalized representation.
- Avoid destructive compatibility normalization.
- Resolve explicit user language preferences before probabilistic detection.
- Avoid guessing when language detection confidence is insufficient.
- Preserve names, addresses, identifiers and reference numbers.
- Keep translation separate from interpretation and execution.
- Evaluate model capability independently for each language and task.

Language detection is not an authorization mechanism. Language selection cannot change execution permissions or domain policy.

Additional languages can be introduced through the language metadata and evaluation infrastructure without changing the execution kernel.

---

## Domain skills

Skills provide domain-specific instructions and interpretation context.

The intended skill format follows the [Agent Skills convention](https://github.com/janestreet/agent_skills), using a `SKILL.md` file with YAML frontmatter and domain instructions.

A skill describes how the intelligence layer should interpret a particular category of request. It does not grant execution permissions.

### Initial domain catalogue

| Domain | Skill identifier | Purpose |
|---|---|---|
| General customer service | `general-customer-service` | General inquiries, support requests and customer communication |
| E-commerce | `e-commerce` | Product, order, delivery and return-related requests |
| Travel and hotel reservations | `travel-hotel-reservation` | Accommodation, travel and reservation workflows |
| Booking | `booking` | Appointments, meetings, venues and time- or resource-based bookings |
| Bid inquiry | `bid-inquiry` | Commercial inquiries, RFQs, RFPs, tenders and procurement workflows |

### Skill structure

A skill package can contain:

```text
skills/
└── general-customer-service/
    ├── SKILL.md
    └── references/
```

The manifest provides machine-readable metadata. The instruction file provides domain-specific interpretation guidance.

The skill subsystem is intended to provide:

- Manifest parsing and validation.
- Skill discovery and registration.
- Explicit skill resolution.
- Controlled instruction loading.
- Bounded context construction.
- Structured proposal validation.

The runtime remains responsible for deciding whether any proposed action is permitted.

---

## Execution and planning

Sovereign separates interpretation from execution.

A natural-language request is not an execution plan. A model-generated action is not an authorized operation.

The intended lifecycle is:

1. Receive the request.
2. Resolve the relevant language and domain.
3. Load the applicable skill.
4. Obtain a structured proposal from the intelligence layer.
5. Validate the proposal against the expected schema.
6. Construct an execution plan.
7. Check capabilities and authorization.
8. Dispatch permitted operations.
9. Validate handler results.
10. Persist the outcome.

The planner and dispatcher are deterministic components. They do not delegate their authority to the intelligence provider.

### Execution invariants

The architecture is intended to enforce:

- Exact action resolution.
- Validated payloads.
- Controlled handler invocation.
- Validated handler results.
- Explicit failure states.
- No model-controlled state transitions.
- No implicit permission escalation.
- No false claims of successful external execution.

A successful interpretation is not a successful execution. A successful dispatch is not necessarily confirmation from an external service. The runtime must preserve these distinctions.

---

## Persistence and reliability

Persistent execution records are important for workflows involving reservations, orders, bookings and other operations with external consequences.

The persistence architecture is intended to support:

- Durable execution records.
- Plan identity and digest binding.
- Idempotency controls.
- Reservation lifecycle tracking.
- Backend reconciliation.
- Recovery after process interruption.
- Explicit handling of uncertain external outcomes.

### Reservations and idempotency

Reservation operations require particular care.

A reservation record and an external booking are not the same thing. A local database transaction cannot guarantee that an external provider completed an operation exactly once.

Sovereign therefore treats external execution and reconciliation as separate concerns.

The system should distinguish between:

- Proposed.
- Planned.
- Pending.
- Reserved.
- Executed.
- Confirmed.
- Failed.
- Unknown or awaiting reconciliation.

The exact lifecycle is determined by the relevant runtime contract and external backend.

**Important reliability boundary:** durable records, idempotency keys and reconciliation improve recovery and reduce duplicate operations. They do not independently establish universal exactly-once execution across external systems.

---

## External integrations

External services should be accessed through explicit adapters and registered capabilities.

Examples include:

- E-commerce platforms.
- Booking and reservation providers.
- Hotel and travel systems.
- Customer relationship management systems.
- Business inquiry and bid-management platforms.
- Payment and order-management services.

The integration layer should expose narrow operations with explicit input and output contracts.

An external provider's response must be validated before the runtime treats it as an authoritative result.

A model cannot manufacture an external confirmation.

---

## Security model

Sovereign follows a deny-by-default approach to execution authority.

### Trust boundaries

| Component | Trust level |
|---|---|
| Deterministic kernel | Execution authority |
| Registered capability definitions | Application-controlled |
| Policy and validation | Execution gate |
| Persistence layer | Authoritative for recorded local state |
| External service responses | Untrusted until validated |
| Language model output | Untrusted proposal |
| User-provided content | Untrusted input |
| Skill instructions | Domain guidance, not permissions |

### Security requirements

- Validate all model-generated structured output.
- Treat prompt content as untrusted.
- Keep secrets outside prompts and skill instructions.
- Restrict external operations to registered handlers.
- Apply authorization independently of model output.
- Avoid exposing unrestricted filesystem, database or network access to models.
- Preserve auditability of execution decisions.
- Reject malformed, unexpected or unauthorized proposals.
- Keep policy enforcement outside probabilistic inference.

The model should never become the source of truth for application state.

---

## Technology

| Component | Technology |
|---|---|
| Runtime | Python 3.11+ |
| Packaging | Hatchling |
| Intelligence backend | Ollama-compatible local models |
| Structured data | JSON and validated Python types |
| Persistence | SQLite-backed components |
| Testing | pytest |
| Static analysis | Ruff and mypy |

The core package is designed to keep mandatory runtime dependencies minimal. Optional integrations and extensions may introduce their own dependencies.

---

## Installation

Clone the repository:

```bash
git clone https://github.com/starwalkerz/Sovereign_Engine_Robotics.git
cd Sovereign_Engine_Robotics
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it.

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the package in editable mode:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

For development and testing, install the declared development extra:

```bash
python -m pip install -e ".[dev]"
```

The development extra declares pytest, pytest-cov, Hypothesis, Ruff, mypy and the `build` frontend. Hatchling is the PEP 517 build backend declared in `pyproject.toml` and is installed as a build-system requirement by compliant installers.

The project declares Python 3.11 or newer and currently has no mandatory runtime dependencies. The robotics simulation and temporal primitives are dependency-free. Install additional dependencies only when required by an optional subsystem.

### Installation notes and current packaging caveat

The package metadata configures the wheel to include both `sovereign` and `sovereign_robotics`. A clean wheel/sdist build and installation have not yet been verified for this checkpoint; see [Project status and verification](#project-status-and-verification).

`pyproject.toml` currently declares a `sovereign` console-script entry point targeting `sovereign.cli.main:main`. That target is not present in the uploaded source checkpoint. Do not rely on the `sovereign` shell command until the entry point is implemented or corrected and verified. The documented examples below use direct Python imports instead.

---

## Local model setup

Ollama is optional. The core engine, deterministic workflows, robotics temporal primitives and planar-arm simulation do not require a model provider.

If you want model-assisted interpretation, install [Ollama](https://ollama.com/) and start its local service. Provider setup is separate from package installation:

```bash
ollama pull qwen3.5:9b
```

Larger or smaller model variants can be evaluated where memory and inference capacity permit.

The command above is an example model selection, not a mandatory dependency. The model catalogue is a candidate list, not an assertion that every candidate is installed or qualified for production use. Verify the model tag, license, hardware requirements and language/task performance before deployment.

Model availability, licensing and language performance should be checked before deployment.

---

## Testing

Run the test suite:

```bash
python -m pytest
```

Run static analysis:

```bash
ruff check .
```

Run type checking:

```bash
mypy sovereign
```

The project targets a high test-coverage standard. Coverage thresholds should be enforced by the repository's test configuration and CI pipeline rather than inferred from the presence of test files.

Tests should cover both successful operations and failure boundaries, especially:

- Invalid plans.
- Unauthorized capabilities.
- Malformed model proposals.
- Handler exceptions.
- Persistence failures.
- Duplicate requests.
- Reservation reconciliation.
- Language ambiguity.
- Invalid skill metadata.
- Unexpected external responses.

Integration tests should use controlled mocks or test backends. Production external operations must never be invoked accidentally by unit tests.


### Provider-independent startup verification

The test suite must explicitly verify that Sovereign can initialize and execute deterministic workflows without an LLM provider or external integrations.

Required verification scenarios:

- Startup with no provider configuration.
- Startup with missing provider credentials.
- Startup with an unreachable configured provider.
- Explicit unavailable results for model-dependent operations.
- No silent model substitution.
- Successful deterministic workflows without an LLM.
- Skill discovery and validation without an LLM.
- External integrations disabled by default.
- Rejection of unauthorized external actions.
- Successful initialization and recovery of persistence components.
- Clean shutdown when optional subsystems are unavailable.

### Integrated repository verification

A release must not be described as runnable solely because individual modules or persistence components pass isolated tests.

Verification must include:

1. Package imports.
2. CLI startup.
3. Core initialization without a provider.
4. Deterministic workflow execution.
5. Skill validation.
6. Model-unavailable behavior.
7. External integration authorization.
8. Persistence and recovery.
9. Complete test suite.
10. Package build and installation.

Unverified capabilities must be identified explicitly. Documentation must distinguish implemented, tested, and planned functionality.


---

## Repository structure

The uploaded alpha checkpoint is organized as follows. The tree emphasizes the principal modules; individual Python files and test files are omitted where their containing package is shown.

```text
Sovereign_Engine_Robotics/
├── sovereign/                       # General-purpose deterministic engine
│   ├── capabilities/                # Registered capability catalogue/integrations
│   ├── core/                        # Types, policy, state, contracts, hashing, events
│   ├── evidence/                    # Claims, verification, audit and evidence ledger
│   ├── harness/                     # Planning, validation, authorization and execution
│   ├── languages/                   # Language metadata, detection and normalization
│   ├── models/                       # Model interfaces and optional Ollama adapter
│   ├── runtime/                      # Dispatcher, execution, recovery and persistence
│   └── skills/                       # Skill manifests, registry, loader and validation
│
├── sovereign_robotics/              # Optional robotics sibling package
│   ├── actuators/                    # Hardware-independent actuator contracts
│   ├── cycles/                       # Cycle definitions, phase and coordination
│   ├── kairos/                       # Telemetry, phase estimation and anomaly analysis
│   ├── safety/                       # Software interlock and command validation
│   ├── sensors/                      # Sensor contracts, normalization and registry
│   └── simulation/                   # Planar arm, kinematics and pick-and-place demo
│
├── skills/                          # Existing general/business Agent Skills
│   ├── bid-inquiry/
│   ├── booking/
│   ├── e-commerce/
│   ├── general-customer-service/
│   └── travel-hotel-reservation/
│
├── tests/
│   ├── unit/                         # Core, harness, runtime and persistence tests
│   ├── languages/
│   ├── models/
│   ├── robotics/                     # Robotics package tests
│   └── skills/
│
├── docs/robotics/                    # Robotics architecture and status documents
├── ARCHITECTURE.md
├── THREAT_MODEL.md
├── LICENSE
├── pyproject.toml
└── README.md
```

The `sovereign` and `sovereign_robotics` packages are separate siblings. The general-purpose execution kernel does not require the robotics package's hardware interfaces, simulation or temporal analysis. Conversely, robotics components use explicit interfaces and do not replace the core engine's authorization and execution authority.

The proposed robotics skill-definition bundle is a separate documentation/skill layer and is not yet part of this checkpoint. Its intended location and contents are described in [Robotics skills and package boundary](#robotics-skills-and-package-boundary).
---

## Development roadmap

The project is being developed in stages.

### Stage 1 — Deterministic execution foundation

- Planning and execution contracts.
- Dispatcher and capability resolution.
- Validation and controlled outcomes.
- Persistence and execution records.
- Reservation and idempotency boundaries.

### Stage 2 — Skill infrastructure

- Agent Skills-compatible manifests.
- Skill registry and resolver.
- Instruction loading.
- Context construction.
- Structured proposal validation.

### Stage 3 — Multilingual infrastructure

- Finnish, Swedish, English and Kiswahili.
- Unicode-safe normalization.
- Language resolution and preference handling.
- Terminology management.
- Evaluation datasets and language-specific capability profiles.

### Stage 4 — Local intelligence

- Ollama client.
- Model catalogue.
- Model capability registry.
- Evaluation-based routing.
- Bounded skill interpreter.
- Structured-output validation.

### Stage 5 — Business domain workflows

- General customer service.
- E-commerce assistance.
- Travel and hotel reservations.
- Booking and bid inquiries.

### Stage 6 — Reliability and production hardening

- Dispatcher integration verification.
- Persistent execution recovery.
- External backend reconciliation.
- Security and adversarial testing.
- CI enforcement.
- Performance and multilingual evaluation.

---

## Design philosophy

Sovereign is not intended to maximize the autonomy of a language model.

It is intended to maximize the reliability of a system that uses language models.

There is an important architectural distinction between a system that asks an AI to perform an operation and a system that uses AI to interpret a request before a controlled execution engine decides what can happen.

The first makes the model part of the authority structure.

The second makes the model a replaceable intelligence component.

Sovereign adopts the second approach.

This means that the system can benefit from increasingly capable open-weight models without allowing improvements in probabilistic inference to weaken deterministic guarantees.

The execution kernel remains the foundation. Intelligence is an extension.

---

# Sovereign Engine — Core Usage Guide

## 1. Overview

Sovereign Engine is a deterministic execution framework with a modular, multilingual, model-assisted architecture.

The engine separates:
- Deterministic execution and state management.
- Model-based interpretation and planning.
- Domain-specific skill selection.
- Authorization and policy enforcement.
- External service integrations.
- Durable execution and reservation records.

Self-hosted language models provide interpretation and recommendations. They do not independently authorize operations or control persistent engine state.

## 2. Architecture

The operational sequence is:

1. Receive a user request.
2. Detect language and interpret the request.
3. Select an appropriate language model.
4. Resolve the relevant domain skill.
5. Produce a structured execution proposal.
6. Validate the proposal against deterministic policies.
7. Obtain the required authorization.
8. Construct and validate an execution plan.
9. Persist execution intent and idempotency records.
10. Dispatch authorized actions.
11. Record action outcomes.
12. Reconcile uncertain external outcomes.
13. Finalize execution and reservation records.

## 3. Model Configuration

When model-assisted interpretation is required, configure an available self-hosted model through the engine's model configuration and routing interfaces. This configuration is optional: deterministic workflows and the robotics simulation do not require a model provider.

Recommended operating principles:

- Keep model inference separate from authorization.
- Select models according to language and task requirements.
- Allow deterministic fallback when inference is unavailable.
- Treat model output as untrusted input.
- Never allow a model to bypass policy validation.

Ollama can be used as a local model-serving backend where supported by the configured adapter.

## 4. Domain Skills

Domain skills provide specialized operational instructions.

The intended domains are:

- General customer service.
- E-commerce.
- Travel and hotel reservations.
- Booking and bid inquiries.

Skills should define their capabilities, required information, escalation conditions and permitted operations.

Skill selection does not grant execution privileges.

## 5. Execution and Persistence

Execution records are maintained through SQLite-backed persistence.

The journal tracks:

- Execution identity.
- Idempotency keys.
- Plan identity and digest.
- Reservation identity.
- Individual action status.
- Recorded outputs and errors.
- Execution timestamps.

An interrupted execution must be reconciled before uncertain actions can be considered complete.

SQLite durability does not guarantee exactly-once execution across external systems.

## 6. Reservations

Reservations must be treated as externally confirmed operations.

The engine should distinguish:

- Proposed reservations.
- Authorized reservations.
- Submitted reservations.
- Confirmed reservations.
- Failed reservations.
- Reservations requiring reconciliation.

Never report a reservation as confirmed solely because a request was submitted.

## 7. Security

Operational security principles:

- Explicit authorization before external actions.
- Strict action registry and handler boundaries.
- Input and payload validation.
- Idempotency protection.
- Durable execution journaling.
- External outcome reconciliation.
- Controlled error handling and escalation.

Models and domain skills must never override these controls.

## 8. Deployment

Recommended deployment sequence:

1. Install the project in an isolated Python environment.
2. Install dependencies declared by the project.
3. Configure the SQLite persistence location.
4. Register available domain skills.
5. Configure authorization policies.
6. Configure external service adapters only when required.
7. Configure a model-serving backend only when model-assisted operations are required.
8. Start the engine through a verified application entry point or the documented Python integration.
9. Monitor execution and reconciliation records.

Use the repository's declared dependency manager and entry points rather than assuming a particular launch command.

## 9. Operational Readiness

Before production deployment, verify:

- Model backend availability.
- Skill discovery and loading.
- Authorization enforcement.
- Persistence durability.
- External service idempotency.
- Interrupted execution reconciliation.
- Reservation backend reconciliation.
- Credential and secret management.

The engine should fail closed when authorization, persistence or required external reconciliation is unavailable.

## 10. Design Principle

Sovereign Engine follows one central principle:

**Intelligence may propose. Deterministic infrastructure decides. Authorized execution changes the world.**


---

## Robotics extension: optional Physical Intelligence Layer

The robotics architecture has two distinct optional dimensions that must not be conflated:

1. **Intelligence providers** supply model-dependent interpretation or proposal generation.
2. **The Physical Intelligence Layer** connects the engine to physical sensors, actuators and robotics hardware.

Neither is a prerequisite for starting or using the deterministic core for operations that do not require that capability.

### Operation without the Physical Intelligence Layer

The Core Engine can be used without a physical robot or hardware integration. This configuration supports:

- Core-engine development and testing.
- Deterministic planning and execution workflows.
- Skill discovery, loading and validation.
- Temporal-cycle modelling and analysis.
- Robotics interface development.
- The included software-only planar-arm demonstrator.
- Simulation and offline experimentation supported by the available modules.

The included planar-arm simulation is an executable software demonstrator; it is not a physical robot and does not require one.

### Operation with the Physical Intelligence Layer

When compatible hardware adapters and the necessary independent safety systems are provided, the robotics package is intended to connect the engine to physical sensors and actuators.

The physical integration boundary may include:

- Cameras and machine-vision systems.
- Encoders and position sensors.
- Distance, proximity and range sensors.
- Force and torque sensors.
- Environmental sensors.
- Robotic arms, joints and grippers.
- Mobile platforms and navigation systems.
- Conveyors, sorting equipment and manufacturing machinery.

The current repository supplies hardware-independent sensor and actuator contracts, registries, normalization and software command validation. It does **not** include production hardware drivers or a complete physical command gateway. Registering an actuator interface does not itself authorize or submit a physical command.

### Capability absence is explicit

A missing hardware adapter must affect only operations that require that adapter. It must not prevent unrelated deterministic workflows from running. A hardware-dependent operation must report that its capability is unavailable; the system must not silently substitute simulated hardware or claim that a physical action occurred.

The same rule applies independently to model providers: the absence of an LLM must not break deterministic operations, and model-dependent work must report that the provider is unavailable.

### Separation of authority

The architecture distinguishes:

| Layer | Responsibility |
|---|---|
| Intelligence provider | Interpret information and propose candidate actions |
| Skill | Describe a capability, procedure, preconditions and expected outcomes |
| Core execution kernel | Validate plans, enforce capabilities and authorization, manage state and execution records |
| Physical adapter | Expose device capabilities, accept supported interface operations and return feedback |
| Independent safety system | Provide safety-rated protective functions and inhibit unsafe motion independently of this Python process |

A model, skill or composed workflow cannot grant itself permissions, change hardware limits, bypass the Kernel, or authorize its own physical execution.

---

## Robotics temporal architecture and multi-rate cycles

The robotics extension separates nominal cycle definitions from measured observations and separates supervisory coordination from lower-level actuator control.

### Supervisory and actuator cycles

A supervisory cycle may coordinate environmental assessment, task interpretation, skill selection, planning, workflow progression and review of execution feedback. An actuator cycle handles the lower-level device control and feedback required by the hardware.

These processes operate at different timescales and should not be collapsed into one undifferentiated loop. A high-level decision need not be recomputed at every actuator update; a lower-level controller must not wait for a language model to respond at every control step.

The intended coordination pattern is:

1. The supervisory process establishes an objective or candidate action.
2. The deterministic runtime validates and authorizes any operation that is to be executed.
3. An approved target or command is passed through the appropriate separately supervised control boundary.
4. The actuator controller performs its local control and returns measured feedback.
5. Sensor observations update the system's view of the physical state.
6. The supervisory process reassesses the objective when required.

Actual rates, deadlines, scheduling guarantees and synchronization requirements depend on the hardware and implementation. The repository does not prescribe universal supervisory or actuator frequencies and does not claim hard-real-time scheduling.

### Temporal primitives

`sovereign_robotics.cycles` provides:

- `CycleDefinition` for nominal process identity and expected frequency.
- `CycleObservation` for measured phase and optional measured frequency at a monotonic timestamp.
- `CycleCoupling` for a declarative desired phase relationship.
- `SynchronizationRule` for evaluating a phase relationship subject to tolerance, freshness and observation-quality constraints.
- `CycleCoordinator` for deterministic in-memory evaluation and snapshots.

A nominal frequency or desired phase does not prove that a physical mechanism achieved that state. Coupling values are analytical signals, not motor commands, trajectories, torque requests or authorization to move.

### Time and phase contracts

- Timestamps supplied to one coordinator use the same monotonic clock domain and are expressed in seconds.
- They are not Unix timestamps and must not be mixed with wall-clock time.
- Observations from one cycle arrive in non-decreasing timestamp order.
- Phases are in radians and normalized to `[0, 2*pi)`.
- Relative phase error uses the shortest signed angular displacement in `[-pi, pi]`.
- Future observations are rejected during snapshot evaluation.

See [Temporal Foundation](docs/robotics/TEMPORAL_FOUNDATION.md) for the complete contracts and limitations.

---

## KAIROS telemetry and phase analysis

KAIROS is the temporal observation and analysis layer above the cycle primitives. In this repository it is an analytical subsystem, not an actuator scheduler or safety controller.

The initial implementation includes:

- `TelemetrySample` for immutable normalized observations with monotonic timestamps, source, quality, optional sequence number and optional estimated mechanical phase.
- `TelemetryBuffer` for bounded per-cycle telemetry history.
- `EncoderPhaseEstimator` for rotary encoder angle and approximately harmonic oscillation estimated from position plus velocity.
- `PhaseConditionedProfile` for expected channel means and standard deviations over evenly spaced phase bins.
- `ResidualCalculator` for phase-conditioned residual calculations with interpolation between adjacent bins.
- `AnomalyDetector` for normal, warning, critical or insufficient-data classifications.

For oscillation, the estimator uses the model `x = centre + amplitude*cos(phase)` and `v = -amplitude*omega*sin(phase)`. Position alone is insufficient to disambiguate direction over an oscillation.

Encoder phase is derived from measured encoder state, not wall-clock elapsed time. Frequency is estimated from successive phase observations. Sampling must satisfy the configured Nyquist bound; phase jumps beyond the configured frequency bound are rejected. The estimator reports frequency magnitude, not signed velocity.

Phase-conditioned profiles are supplied explicitly. The current implementation does not silently train baselines from live telemetry, label unverified data as healthy or adapt thresholds autonomously. Baseline creation, qualification, versioning and approval remain separate future capabilities.

KAIROS emits observations, residuals and anomaly classifications only. It does not stop a motor, change a trajectory, authorize motion or directly command an actuator. See [Temporal Foundation](docs/robotics/TEMPORAL_FOUNDATION.md).

---

## Robotics sensor, actuator and software safety interfaces

The current sensor path is:

```text
Sensor adapter
    -> SensorPacket
    -> SensorNormalizer
    -> SensorRegistry
    -> NormalizedSensorSample
    -> KAIROS TelemetrySample
```

A sensor packet carries raw values, units, frame, timestamp, sequence and quality. The normalizer applies explicit unit conversion and strict frame checks. The registry tracks identity and monotonic ordering. The current implementation does not synchronize clocks across sensors or invent coordinate transforms.

The actuator boundary provides immutable `ActuatorCommand` proposals, actuator capabilities, joint limits and feedback contracts. An actuator adapter exposes capabilities and feedback; registration in `ActuatorRegistry` is not authorization and does not submit a command.

`ActuatorSafetyValidator` checks software-side conditions including:

- Actuator identity.
- Command issue time, expiry and validity duration.
- Actuator command timeout.
- Fresh and permissive interlock state.
- Emergency-stop, guard and hardware-health flags as represented by the supplied interlock state.
- Known joints and configured position/velocity limits.
- Strictly increasing accepted command sequence numbers.

Rejected commands do not advance the accepted sequence counter. Sequence reset is intended only during an externally supervised re-arm procedure.

### Physical safety disclaimer

These Python checks are defense-in-depth only. They are not safety-rated independent hardware interlocks and must never be treated as a substitute for an emergency-stop circuit, safety PLC, drive-level limits, watchdog, safe torque off, guarding, risk assessment or applicable machinery standards.

A production robot must remain safe if Python, KAIROS, ROS 2, the operating system, the network, a model provider or the application process stalls or fails. Emergency-stop and safety-rated motion inhibition must be implemented and validated independently of this repository's application runtime.

Current limitations include no production hardware drivers, no independent physical command gateway, no sensor clock synchronization, no general coordinate-transform subsystem, and no acceleration, jerk, torque, workspace collision or dynamic-stability validation. See [Robotics Interfaces and Safety](docs/robotics/INTERFACES_AND_SAFETY.md).

---

## Planar-arm simulation: quick start and usage

The repository includes a dependency-free two-joint planar-arm demonstrator. It is the current executable robotics example and is suitable for testing the software contracts without physical hardware, ROS 2, Gazebo, MuJoCo, a GPU or an LLM provider.

### Run the deterministic pick-and-place example

From the repository root, after installing the package, run:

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

The same code can be saved as `examples/planar_arm_pick_place.py` in a local working copy and run with:

```bash
python examples/planar_arm_pick_place.py
```

The `examples/` file is a suggested local convenience file; it is not included in the current checkpoint.

### Kinematics

```python
from sovereign_robotics.simulation import (
    ElbowBranch,
    PlanarArmKinematics,
)

kinematics = PlanarArmKinematics(upper_link=1.0, forearm_link=1.0)
angles = kinematics.inverse(
    x=1.0,
    y=1.0,
    branch=ElbowBranch.DOWN,
)
position = kinematics.forward(angles)
print(angles)
print(position)
```

The inverse solver supports elbow-up and elbow-down solutions and rejects unreachable targets. Joint angles are in radians; Cartesian coordinates use the same length unit as the configured link lengths.

### KAIROS observation of the simulated arm

The `PlanarArmKAIROSMonitor` reads measured simulated actuator feedback, estimates joint phase and submits observations to `CycleCoordinator`. It does not issue actuator commands.

The monitor's nominal frequencies are configuration values; phase is derived from observed encoder positions. A joint angle is a meaningful recurring phase coordinate only when the motion being analyzed is meaningfully cyclic. The monitor does not infer a periodic motion model from one position sample.

### Simulation limitations

The demonstrator is a software integration test, not a physics engine or digital twin. The binary gripper is represented as open/closed state. The simulator does not model object geometry, contact, forces, gravity, slip, obstacles, self-collision, torque, acceleration, jerk, trajectory optimization, hard-real-time control or physical hardware. A successful simulated task does not establish that a real robot can safely perform the same motion.

See [Minimal Planar Arm Demonstrator](docs/robotics/PLANAR_ARM_SIMULATION.md).

---

## Robotics skills and package boundary

The repository already contains a general-purpose Agent Skills subsystem under `sovereign/skills/` and existing business-domain skill folders under `skills/`. Robotics skill definitions are an additional domain-specific layer; they must not replace the existing loader, registry or Kernel authority.

The proposed robotics skill bundle is to be kept in a dedicated, portable directory so it can be reviewed and transferred as a unit. The exact folder name and metadata layout will be checked against the existing loader before integration. The following is the intended organization, not a claim that these files are already present in this checkpoint:

```text
robotics/
├── README.md
├── ARCHITECTURE.md
├── STATUS.md
├── skills/
│   ├── environment-surveyor/
│   │   └── SKILL.md
│   ├── skill-learner/
│   │   └── SKILL.md
│   ├── skill-refiner/
│   │   └── SKILL.md
│   ├── skill-composer/
│   │   └── SKILL.md
│   ├── item-sorter/
│   │   └── SKILL.md
│   ├── pcb-assembler/
│   │   └── SKILL.md
│   ├── image-generator/
│   │   └── SKILL.md
│   └── 3d-print-generator/
│       └── SKILL.md
├── schemas/
├── interfaces/
├── adapters/
├── tests/
└── examples/
```

The eight initial skill definitions are:

| Skill | Role | Category | Current status |
|---|---|---|---|
| Environment Surveyor | Establishes an evidence-based representation of the observed environment, including freshness and uncertainty | Foundational | Drafted; integration pending |
| Skill Learner | Derives candidate reusable skill definitions from demonstrations and execution evidence | Foundational | Drafted; integration pending |
| Skill Refiner | Proposes evidence-based improvements to existing skills while preserving constraints and provenance | Foundational | Drafted; integration pending |
| Skill Composer | Constructs proposed workflows from compatible skills and reports dependencies and conflicts | Foundational | Drafted; integration pending |
| Item Sorter | Supports item identification, classification, destination assignment and authorized sorting workflows | Domain-specific | Drafted; integration pending |
| PCB Assembler | Supports controlled PCB component identification, placement planning and verification | Domain-specific | Drafted; integration pending |
| Image Generator | Defines a provider-neutral visual-generation workflow | Domain-specific | Drafted; integration pending |
| 3D Print Generator | Supports model preparation, mesh validation and manufacturing preparation | Domain-specific | Drafted; integration pending |

A skill definition describes a capability and its procedure. It does not itself implement a Python adapter, create a hardware driver, grant permissions or authorize physical execution.

### Skill lifecycle and governance

The intended lifecycle is:

1. Discover a required capability.
2. Learn or draft a candidate definition where appropriate.
3. Define purpose, activation conditions, inputs, outputs, procedure, preconditions, postconditions and constraints.
4. Validate metadata, contracts, dependencies and safety boundaries.
5. Approve and register the skill through the authorized engine process.
6. Compose compatible skills into a proposed workflow.
7. Obtain Kernel authorization for any operation requiring execution.
8. Execute through the appropriate controlled interface.
9. Verify actual outcomes against expected postconditions.
10. Refine the skill using traceable evidence and review.

Learning, refining or composing a skill must not automatically authorize it. Skills cannot grant themselves permissions, modify actuator limits, bypass policy or declare an unverified physical result successful.

### Why a dedicated directory

A separate robotics skill bundle keeps domain instructions, schemas, interface documentation, examples and tests together. It is portable and can be copied or extracted without scattering robotics-specific files through the general engine. The Python runtime remains in `sovereign_robotics/`; the dedicated `robotics/` directory is for skill definitions and their supporting package material. These are complementary boundaries, not competing execution kernels.

---

## Project status and verification

This README describes the uploaded alpha checkpoint, not a claim that every planned integration is complete. The authoritative handover details are in [docs/robotics/PROJECT_STATUS.md](docs/robotics/PROJECT_STATUS.md).

### Implemented in the checkpoint

- Existing deterministic `sovereign` execution kernel and its supporting modules.
- Optional sibling package `sovereign_robotics`.
- Temporal cycle definitions, observations, phase arithmetic, coupling, synchronization and coordinator.
- KAIROS telemetry buffers, encoder phase estimation, phase-conditioned residual analysis and anomaly classification.
- Hardware-independent sensor contracts, normalization and registry.
- Hardware-independent actuator contracts, joint limits, command/feedback types and registry.
- Software interlock state and fail-closed actuator command validation.
- Two-link planar-arm kinematics and velocity-limited simulation.
- KAIROS bridge for observing simulated joint phase.
- Deterministic simulated pick-and-place workflow.
- Robotics tests for the implemented modules.

### Drafted or planned, not implemented as complete capabilities

- The eight robotics skill definitions listed above: drafted, but not yet integrated into the repository's skill loader or validated against its metadata conventions.
- Production sensor drivers and hardware adapters.
- Production actuator drivers and a separately supervised physical command gateway.
- Safety-rated emergency-stop, safety PLC, watchdog, safe-torque-off and protective hardware integration.
- General coordinate transforms and cross-sensor clock synchronization.
- Collision checking, trajectory optimization and dynamic stability analysis.
- Automatic KAIROS baseline training, qualification and adaptation.
- Hardware-in-the-loop and physical robot acceptance testing.

### Recorded verification for this checkpoint

The uploaded project-status record reports:

| Check | Recorded result |
|---|---|
| Robotics tests | 58 passed |
| Full repository test suite | 243 passed, 40 failed |
| Python compilation (`compileall`) | Passed |
| Direct import and deterministic pick-and-place smoke test | Passed |
| Ruff | Not run; tool unavailable in the recorded environment |
| Hatchling wheel/sdist build | Not verified; build tooling unavailable |
| Clean-environment package installation | Not verified |
| mypy | Not verified |

The 40 full-suite failures are recorded as inherited engine-defect categories in `docs/robotics/PROJECT_STATUS.md`, including skill-context, harness parser/planning/authorization, reservation hashing/migrations, execution-journal and runtime/store issues. They must not be described as robotics test failures. Do not silently classify them as fixed; rerun the suite before changing this status.

### Reproduce the recorded checks

From the repository root, with the development dependencies installed:

```bash
python -m pytest tests/robotics -q
python -m pytest -q
python -m compileall -q sovereign sovereign_robotics tests
```

The robotics-only suite is the focused acceptance gate for the current robotics modules. The complete suite is still required for final integration. The current full-suite baseline is not clean, as recorded above.

### Remaining release gates

1. Verify Hatchling packaging and confirm both `sovereign` and `sovereign_robotics` are present in the built distribution.
2. Verify editable installation and clean-environment installation.
3. Resolve or correct the declared console-script entry point.
4. Integrate and validate the eight robotics skill definitions against the actual loader.
5. Verify Core Engine startup without a configured model provider.
6. Verify robotics package import and simulation without the Physical Intelligence Layer, ROS 2, an external simulator or GPU.
7. Verify that missing hardware capabilities are reported explicitly and do not result in simulated or fabricated physical success.
8. Re-run robotics and full regression suites and update the status with actual results.

---

## License

Sovereign Engine is released under the MIT License.

See [LICENSE](LICENSE) for the full license text.

---

**Repository:** [starwalkerz/Sovereign_Engine_Robotics](https://github.com/starwalkerz/Sovereign_Engine_Robotics)

## Robotics temporal runtime and KAIROS

The optional `sovereign_robotics` package provides deterministic, hardware-independent
cycle primitives and KAIROS telemetry analysis. The initial KAIROS layer supports
validated timestamped telemetry, encoder-derived phase estimates, phase-conditioned
residual analysis and deterministic anomaly classification. It does not schedule
hard-real-time control, train baselines automatically, authorize motion or command
actuators. See [`docs/robotics/TEMPORAL_FOUNDATION.md`](docs/robotics/TEMPORAL_FOUNDATION.md).
