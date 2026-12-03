# Robotics Skill Bundle

This directory contains the portable Agent Skills-compatible instruction definitions for the Sovereign Engine robotics domain.

## Contents

- `skills/environment-surveyor/`
- `skills/skill-learner/`
- `skills/skill-refiner/`
- `skills/skill-composer/`
- `skills/item-sorter/`
- `skills/pcb-assembler/`
- `skills/image-generator/`
- `skills/3d-print-generator/`

Each directory contains one `SKILL.md` with YAML frontmatter (`name`, `description`, and a unique `domain`) followed by the skill instructions.

## Discover and load

From the repository root:

```python
from pathlib import Path

from sovereign.skills import SkillContext, SkillLoader, SkillRegistry

registry = SkillRegistry()
registry.discover(Path("robotics") / "skills")

loader = SkillLoader()
skill = loader.load(registry.require("environment-surveyor"))
print(skill.instructions)
```

Discovery is explicit. The registry does not scan arbitrary directories automatically. The robotics bundle is deliberately a separate root from the existing business-domain `skills/` directory, while reusing the same manifest parser, registry, loader, resolver, context and proposal-validation interfaces.

## Domain context

Each robotics skill declares a unique `robotics.*` domain. When constructing a `SkillContext`, use the exact domain stored in the selected skill's manifest:

```python
manifest = registry.require("environment-surveyor")
skill = loader.load(manifest)
context = SkillContext.create(
    skill=skill,
    user_input="Survey the work area.",
    language="en",
    domain=manifest.metadata["domain"],
    data={},
)
```

## Authority and safety boundary

These files describe procedures and constraints. They do not implement Python adapters, hardware drivers, actuator gateways or safety-rated systems. They do not grant permissions. A skill may produce a proposal, but authorization and execution remain under the deterministic Kernel and the appropriate independently supervised hardware-safety systems.
