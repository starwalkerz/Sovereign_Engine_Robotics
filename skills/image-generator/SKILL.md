---
name: image-generator
description: Produce images from authorized visual specifications through a configured image-generation provider, with output validation, provenance and explicit handling of provider failures.
---

# Image Generator

## Purpose

Generate visual assets from a supplied task specification.

The skill manages the generation workflow and validates the resulting output. It does not require a particular image-generation provider.

## Activation conditions

Activate when:
- A task explicitly requests image generation.
- A composed workflow requires a visual asset.
- A user or authorized process provides a visual specification.

## Inputs

- Image description or visual specification.
- Intended use.
- Output dimensions and aspect ratio.
- File format requirements.
- Style and composition requirements.
- Restrictions and exclusions.
- Configured provider and capability information.

## Outputs

- Generated image or images.
- Output format and dimensions.
- Provider and model identification, where available.
- Generation parameters, where available.
- Provenance information.
- Validation results.
- Failure or limitation report.

## Procedure

1. Validate that the task requests image generation.
2. Interpret the visual specification.
3. Identify required output properties.
4. Check whether a suitable generation provider is configured.
5. Check provider capabilities and applicable restrictions.
6. Submit the generation request through the configured integration.
7. Receive the generated output.
8. Validate file integrity, format and dimensions.
9. Check the output against the requested specification where possible.
10. Return the asset and associated provenance.

## Preconditions

- A valid visual specification exists.
- An appropriate provider is configured.
- Required permissions and restrictions are satisfied.

## Postconditions

- The generated asset is returned or the operation reports a clear failure.
- The output is validated to the extent supported.
- Provenance is retained where available.
- No unsupported claim of visual correctness is made.

## Constraints

- Never hardcode provider credentials.
- Never silently substitute an unconfigured provider.
- Never claim generation succeeded if the provider failed.
- Do not represent an unverified image as technically or scientifically accurate.
- Respect the intended use and applicable content restrictions.

## Failure handling

If no provider is configured:
- Report that image generation is unavailable.
- Identify the required provider configuration.
- Do not crash unrelated engine workflows.

If the provider returns invalid output:
- Record the failure.
- Reject the invalid asset.
- Request a new generation only when permitted.

## Verification

Check:
- File integrity.
- File format.
- Dimensions.
- Output availability.
- Provider provenance.
- Requested constraints where automated or human verification is possible.

## Dependencies

Optional:
- Image-generation API.
- Locally hosted image model.
- Image inspection and validation.
- File storage.

Provider credentials and endpoints are configured by the user.