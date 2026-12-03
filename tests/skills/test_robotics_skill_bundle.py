"""Integration tests for the portable robotics Agent Skills bundle."""

from pathlib import Path

from sovereign.skills import (
    SkillContext,
    SkillLoader,
    SkillRegistry,
    SkillResolver,
    validate_proposal,
)


ROBOTICS_SKILLS = Path(__file__).resolve().parents[2] / "robotics" / "skills"
EXPECTED_SKILLS = {
    "environment-surveyor",
    "skill-learner",
    "skill-refiner",
    "skill-composer",
    "item-sorter",
    "pcb-assembler",
    "image-generator",
    "3d-print-generator",
}


def test_robotics_bundle_discovers_and_loads_all_skills():
    registry = SkillRegistry()
    discovered = registry.discover(ROBOTICS_SKILLS)

    assert {manifest.name for manifest in discovered} == EXPECTED_SKILLS
    assert set(registry.names()) == EXPECTED_SKILLS

    loader = SkillLoader()
    for manifest in discovered:
        loaded = loader.load(manifest)
        assert loaded.instructions.strip()
        assert manifest.metadata.get("domain", "").startswith("robotics.")


def test_robotics_skills_resolve_to_unique_domains_and_build_contexts():
    registry = SkillRegistry()
    registry.discover(ROBOTICS_SKILLS)
    resolver = SkillResolver(registry)
    loader = SkillLoader()

    domains = set()
    for name in EXPECTED_SKILLS:
        manifest = registry.require(name)
        domain = manifest.metadata["domain"]
        assert domain not in domains
        domains.add(domain)

        resolution = resolver.resolve(domain=domain)
        assert resolution.manifest.name == name

        loaded = loader.load(manifest)
        context = SkillContext.create(
            skill=loaded,
            user_input="Prepare a bounded, reviewable task proposal.",
            language="en",
            domain=domain,
            data={"dry_run": True},
        )
        assert context.skill.manifest.name == name


def test_robotics_skill_proposals_are_validated_but_not_executed():
    registry = SkillRegistry()
    registry.discover(ROBOTICS_SKILLS)

    for name in EXPECTED_SKILLS:
        proposal = validate_proposal(
            {
                "skill_name": name,
                "action": "prepare_plan",
                "arguments": {"dry_run": True},
                "rationale": "Return a proposal for independent review.",
            },
            expected_skill=name,
        )
        assert proposal.skill_name == name
        assert proposal.action == "prepare_plan"
