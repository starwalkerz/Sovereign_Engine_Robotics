# Sovereign Engine Robotics

**A modular, provider-independent robotics architecture built around governed intelligence, composable skills, multi-rate control and an optional Physical Intelligence Layer.**

Sovereign Engine Robotics extends the Sovereign Engine architecture into the domain of physical systems. It is designed to coordinate perception, reasoning, planning, skill execution and physical actuation without making any single AI provider, robotics platform or hardware configuration a mandatory dependency.

The central architectural principle is separation of concerns:

- The **Core Engine** governs execution, coordination and system-level authority.
- **Intelligence providers** supply optional model-dependent capabilities.
- The **Physical Intelligence Layer** connects the engine to physical sensors, actuators and robotics hardware.
- **Skills** define reusable capabilities and task procedures.
- The **Kernel** retains authority over execution, permissions and safety constraints.

The architecture is intended to support both software-only operation and physical robotics deployments.

> **Design principle:** The engine must not depend on the presence of a physical robot or an external AI provider merely to start and perform operations that do not require them.

---

## 1. Architecture Overview

Sovereign Engine Robotics is organized around a modular architecture in which capabilities can be independently configured and composed.

### Core Engine

The Core Engine provides the coordination and governance layer.

Its responsibilities include:

- Configuration loading.
- Skill discovery and validation.
- Workflow construction and coordination.
- Execution-state management.
- Capability and dependency assessment.
- Permission and authorization enforcement.
- Safety-policy enforcement.
- Failure handling and reporting.
- Coordination between supervisory and execution cycles.

The Core Engine should remain operational without physical robotics hardware and without an external LLM provider.

Deterministic workflows and other supported operations should not require an AI model simply to execute.

### Intelligence Providers

Intelligence providers are optional integrations that supply model-dependent reasoning and other capabilities.

The architecture should not require a particular provider, model family, hosted API or locally installed model.

Provider credentials, endpoints and configuration are supplied by the user.

If no provider is configured:

- The Core Engine should still start.
- Configuration and skill validation should remain available.
- Supported deterministic workflows should remain executable.
- Model-dependent operations should report that a provider is unavailable or unconfigured.
- Unrelated workflows must not crash.
- The system must not silently substitute an unconfigured provider or pretend that model-dependent reasoning occurred.

### Physical Intelligence Layer

The Physical Intelligence Layer is an optional extension connecting the Core Engine to the physical environment.

It provides the interfaces through which the engine can receive environmental observations, access physical state and interact with authorized actuators.

Depending on the deployment, this layer may include:

- Cameras and machine vision.
- Distance and proximity sensors.
- Position and orientation sensors.
- Environmental sensors.
- Force and torque sensors.
- Robotic arms and grippers.
- Mobile robotic platforms.
- Conveyors and sorting equipment.
- Specialized manufacturing equipment.
- Other compatible sensor and actuator interfaces.

The Physical Intelligence Layer is not a prerequisite for running the Core Engine.

### Two operating configurations

**Configuration A: Without the Physical Intelligence Layer**

The engine can be used for:

- Software-only development.
- Skill definition and validation.
- Workflow composition.
- Deterministic execution.
- Simulation and testing where suitable simulation interfaces are configured.
- Architecture development.
- Non-robotic applications.

Hardware-dependent operations should report unavailable capabilities rather than crash or pretend that physical execution has taken place.

**Configuration B: With the Physical Intelligence Layer**

When compatible hardware and interfaces are configured, the engine can extend its operation into the physical environment.

It can then coordinate:

- Environmental observations.
- Perception and interpretation.
- Skill selection.
- Task planning.
- Authorized actuator operations.
- Execution feedback.
- Verification and recovery.

The presence of physical hardware does not grant skills or models unrestricted authority over it.

---

## 2. Separation of Intelligence, Governance and Actuation

The architecture distinguishes between three fundamentally different functions.

| Layer | Responsibility |
|---|---|
| Intelligence | Interpretation, inference, planning and candidate decisions |
| Governance | Permissions, policy, validation, execution authority and safety |
| Physical execution | Sensor acquisition, actuator commands and feedback |

An intelligence provider may propose an action. A skill may describe how to perform it. Neither automatically receives authority to execute it.

The Kernel remains responsible for determining whether an operation is permitted.

The same principle applies to composed workflows: combining several individually valid skills does not automatically authorize their execution.

No skill, model or workflow may:

- Grant itself additional permissions.
- Modify actuator safety limits.
- Bypass the Kernel.
- Bypass applicable policy or safety validation.
- Authorize its own physical execution.
- Treat a proposed action as an executed action.
- Represent an unverified physical outcome as successful.

---

## 3. Multi-Rate Temporal Architecture

The robotics architecture uses nested temporal cycles rather than treating every system operation as part of one undifferentiated control loop.

The important distinction is between supervisory decision-making and actuator execution.

### Supervisory cycle

The supervisory cycle coordinates higher-level system activity.

It can include:

- Environmental assessment.
- State interpretation.
- Skill selection.
- Task planning.
- Workflow coordination.
- Reassessment of objectives.
- Review of execution feedback.

This cycle operates at a timescale appropriate to the task and available computational resources.

### Actuator cycle

The actuator cycle handles lower-level physical execution.

It can include:

- Motor commands.
- Position control.
- Velocity control.
- Force control.
- Gripper operation.
- Continuous feedback.
- Local control-loop corrections.

Actuator execution generally requires a faster and more predictable timescale than supervisory reasoning.

### Nested coordination

The two cycles are independently timed but coordinated.

A supervisory decision does not need to be recomputed at every actuator update. Likewise, an actuator controller does not need to wait for a new high-level reasoning operation before performing every control update.

The intended arrangement is:

1. The supervisory cycle establishes an objective or authorized action.
2. The relevant execution interface receives the approved command or target.
3. The actuator cycle performs the required lower-level control.
4. Sensors and execution feedback update the system's understanding of the physical state.
5. The supervisory cycle reassesses the situation when required.

Actual frequencies, synchronization mechanisms, deadlines and control guarantees depend on the hardware and implementation.

The architecture does not prescribe universal control-loop frequencies.

### Temporal coordination and KAIROS

The temporal organization follows the broader KAIROS approach: distinct processes operate on their own cycles while remaining coordinated within a common system.

This permits a hierarchy of processes rather than forcing perception, reasoning, planning and physical actuation into a single clock.

The objective is to make the architecture easier to model, extend and reason about while respecting the timing requirements of physical systems.

---

## 4. Robotics Skills

Skills are modular definitions of capabilities and procedures.

They describe what a capability does, the conditions under which it can be activated, its required inputs, expected outputs, execution procedure, preconditions, postconditions, constraints, failure handling and verification requirements.

A skill is not equivalent to an unrestricted autonomous agent.

It operates within the authority and capability boundaries established by the engine.

### Foundational skills

The initial robotics skill set contains four foundational definitions.

#### Environment Surveyor

Establishes an observable representation of the current environment.

Its responsibilities include:

- Gathering available sensor observations.
- Identifying relevant environmental features.
- Recording object and obstacle observations.
- Assessing the quality and freshness of observations.
- Reporting uncertainty and incomplete information.
- Providing environmental context to other skills.

The Environment Surveyor must distinguish observed information from inferred information.

#### Skill Learner

Supports the acquisition of candidate skills from observations, demonstrations and task execution evidence.

Its responsibilities include:

- Identifying candidate reusable procedures.
- Extracting procedural structure.
- Recording required capabilities and dependencies.
- Defining preconditions and expected outcomes.
- Preserving provenance.
- Identifying uncertainty and missing evidence.

Learning a candidate skill does not automatically authorize its execution.

#### Skill Refiner

Supports evidence-based improvement of existing skill definitions.

Its responsibilities include:

- Reviewing execution outcomes.
- Identifying recurring failures.
- Comparing expected and observed results.
- Proposing procedural improvements.
- Identifying changed assumptions and dependencies.
- Recording revisions and their supporting evidence.

Refinement must not silently remove safety constraints or expand execution permissions.

#### Skill Composer

Constructs workflows from compatible existing skills.

Its responsibilities include:

- Identifying relevant skills.
- Assessing input and output compatibility.
- Mapping dependencies.
- Establishing workflow structure.
- Identifying resource conflicts.
- Defining verification checkpoints.
- Reporting missing capabilities and unresolved assumptions.

The Skill Composer proposes workflows. It does not grant them execution authority.

### Optional domain-specific skills

The initial domain-specific definitions are:

#### Item Sorter

Supports structured item identification, classification, destination assignment and authorized pick-and-place operations.

It must distinguish uncertain classifications from verified ones and avoid blind manipulation attempts.

#### PCB Assembler

Supports controlled printed circuit board assembly.

Its workflow includes board identification, revision verification, bill-of-materials checking, component identification, placement planning, authorized execution and inspection.

Physical placement and electrical functionality are separate verification outcomes.

#### Image Generator

Coordinates the generation of visual assets through a configured image-generation provider.

It is provider-neutral and does not require a particular image-generation API or model.

If no provider is configured, image generation should report its unavailability without disrupting unrelated engine operations.

#### 3D Print Generator

Supports the preparation of 3D-printable models and manufacturing instructions.

Its workflow includes geometry generation, mesh validation, dimensional checks, print-orientation assessment and slicing preparation where supported.

A geometrically valid model is not automatically mechanically adequate or safe to manufacture.

### Initial skill inventory

| Skill | Category | Status |
|---|---|---|
| Environment Surveyor | Foundational | Drafted |
| Skill Learner | Foundational | Drafted |
| Skill Refiner | Foundational | Drafted |
| Skill Composer | Foundational | Drafted |
| Item Sorter | Domain-specific | Drafted |
| PCB Assembler | Domain-specific | Drafted |
| Image Generator | Domain-specific | Drafted |
| 3D Print Generator | Domain-specific | Drafted |

These are skill definitions, not claims that all corresponding hardware integrations, execution interfaces or Python implementations already exist.

---

## 5. Skill Lifecycle and Governance

The skill lifecycle separates the definition of a capability from its authorization and execution.

The intended lifecycle is:

1. **Discovery** — identify a required capability or candidate skill.
2. **Learning** — derive a candidate definition from available evidence where appropriate.
3. **Definition** — specify purpose, activation conditions, inputs, outputs, procedure and constraints.
4. **Validation** — assess structural completeness, dependencies, contracts and safety constraints.
5. **Approval and registration** — make the validated skill available through the authorized registry process.
6. **Composition** — combine compatible skills into a proposed workflow.
7. **Authorization** — have the Kernel and relevant governance mechanisms determine whether execution is permitted.
8. **Execution** — perform authorized operations through the appropriate interfaces.
9. **Verification** — assess actual outcomes against expected postconditions.
10. **Refinement** — propose evidence-based improvements.

A newly learned or modified skill must not automatically become an authorized physical capability.

A composed workflow must not inherit unrestricted authority from its constituent skills.

Execution permissions remain external to the skill definition.

---

## 6. Physical Safety and Execution Boundaries

Physical systems introduce consequences that cannot be treated as ordinary software errors.

The architecture therefore distinguishes between proposing, authorizing, executing and verifying an action.

Relevant safety considerations include:

- Workspace boundaries.
- Collision avoidance.
- Force and torque limits.
- Velocity and acceleration limits.
- Payload limits.
- Tool and gripper constraints.
- Emergency-stop mechanisms.
- Hardware state and fault reporting.
- Sensor validity and freshness.
- Human presence and interaction.
- Equipment-specific operating procedures.

Skills must respect the limits exposed by the configured hardware interfaces.

They must not invent missing hardware capabilities or assume that a device supports a particular operation.

Where necessary information is missing, the system should report the limitation and avoid unsafe execution.

A successful command submission is not proof of successful physical execution.

A successful physical movement is not necessarily proof that the intended task was completed.

Verification must be based on available evidence.

---

## 7. Provider and Hardware Independence

The architecture is designed to avoid unnecessary coupling to external services and particular hardware vendors.

### Model independence

The engine should support different configured intelligence providers without making one provider mandatory.

Provider credentials and endpoints are configured by the user.

No credentials should be hardcoded into the repository.

No unconfigured provider should be silently substituted.

### Hardware independence

The Physical Intelligence Layer should provide an integration boundary between the Core Engine and specific physical devices.

Different hardware configurations may expose different capabilities.

The engine should assess the capabilities actually available rather than assume that all robots share the same interfaces or operating characteristics.

### Optional dependencies

The following are optional and deployment-dependent:

- External LLM APIs.
- Locally hosted language models.
- Image-generation providers.
- Machine-vision systems.
- Cameras and depth sensors.
- Motion-control systems.
- Robotic arms and grippers.
- Mobile platforms.
- CAD and geometry systems.
- PCB assembly equipment.
- 3D printers.
- Simulation environments.

The absence of an optional dependency should affect only the operations that require it.

---

## 8. Failure Handling and Verification

Failures must be explicit, traceable and contained.

The architecture should distinguish between:

- Missing configuration.
- Missing provider.
- Missing hardware.
- Missing capability.
- Invalid input.
- Invalid skill definition.
- Incompatible workflow contracts.
- Authorization failure.
- Safety validation failure.
- Execution failure.
- Verification failure.
- Incomplete or ambiguous physical outcomes.

A failure in one optional integration must not unnecessarily disable unrelated engine functionality.

The system must not silently substitute a capability, fabricate an execution result or report success without supporting evidence.

For physical operations, failure handling should prioritize placing the system in an appropriate safe state according to the configured hardware and safety procedures.

---

## 9. Development Status

The project is being developed incrementally.

The distinction between architectural design, drafted definitions, validated interfaces and implemented execution must remain explicit.

### Defined or drafted

- Separation between Core Engine and optional Physical Intelligence Layer.
- Operation with or without physical hardware as an architectural requirement.
- Independence from mandatory external AI providers.
- Separation between intelligence, governance and physical execution.
- Multi-rate supervisory and actuator cycle architecture.
- Foundational robotics skill definitions.
- Optional domain-specific skill definitions.
- Skill lifecycle and governance principles.
- Explicit failure handling and verification requirements.

### Next development stages

1. Compare skill definition structure and frontmatter with the repository's existing skill loader.
2. Integrate the eight skill files using the repository's established conventions.
3. Validate skill discovery and loading.
4. Verify Core Engine startup without a configured model provider.
5. Verify Core Engine startup without the Physical Intelligence Layer.
6. Validate capability reporting when hardware-dependent operations are unavailable.
7. Implement and test the interfaces required for physical sensor and actuator integration.
8. Test supervisory and actuator cycle coordination.
9. Expand simulation and hardware-in-the-loop verification where supported.

The next stage is integration and validation, not an assumption that all planned functionality is already implemented.

---

## 10. Design Philosophy

Sovereign Engine Robotics is built around a simple proposition:

**Intelligence should be capable of proposing actions without being granted unrestricted authority to execute them.**

A model can reason.  
A skill can define a procedure.  
A workflow can coordinate capabilities.  
A physical interface can expose sensors and actuators.  
But the engine remains responsible for governance.

The same architecture should remain useful whether it is running as a software-only system, in a simulation environment or connected to physical robotics hardware.

The Physical Intelligence Layer extends the engine into the physical world. It does not define whether the engine itself can run.

That separation is fundamental to the design.
