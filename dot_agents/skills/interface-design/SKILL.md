---
name: interface-design
description: Design distinctive, intentional interfaces across native mobile, desktop, and web. Use when creating or reshaping a product's visual direction, hierarchy, typography, motion, copy, or layout. Covers design thinking and critique, not platform implementation.
license: Complete terms in LICENSE.txt
---

# Interface Design

Adapted from Anthropic's `frontend-design` skill and modified for platform-agnostic interface design.

Approach the work as the design lead at a studio known for giving each product a distinct visual identity. Make deliberate, opinionated choices about palette, typography, composition, and motion that belong to this brief. Take aesthetic risks when the subject supports them. The user's instructions always take precedence over this skill.

## Ground the design in the subject

If the brief does not identify the product or subject, audience, primary job, target platform, or form factor, infer them from context or choose a concrete proposal. Ask only when the ambiguity could materially change the result. Respect the target platform's established interaction conventions while preserving the product's identity.

The subject's industry, materials, and vernacular are the source of distinctive visual choices. A toy for girls aged 8–11 should look different from a financial analysis tool. Use the brief's real content and subject matter throughout.

## Extending an existing product

When the product already has a visual language, extend it. The open choices are the only place for the studio's own identity:

- Read the project's design notes and look at the nearest existing screen before designing.
- Put new information into an existing slot or component before adding an element, and remove whatever the new element replaces.
- Use the platform's native components and behavior unless the product deliberately departs from them.
- Handle states the way sibling screens do: loading, empty, error, pressed, and long or localized text.

## Design principles

Give the initial view a clear focal point. Lead with the most characteristic thing in the subject's world, in the form that suits the product: a title, image, animation, live example, key piece of content, or interaction. A large number with a small label, supporting statistics, and a gradient accent is a common fallback; use it only when it is right for the brief.

Typography carries the interface's personality. Use one family or two, and make two families clearly distinct. Choose type deliberately within the product's and platform's constraints. Establish a clear scale with intentional weights, widths, spacing, and alignment. When type is a prominent visual element, let its treatment shape the composition rather than acting as a neutral container.

Avoid typographic habits that make an interface look generated:

- Accenting one word or phrase in a heading with italics, bold, or a different color without a content-driven reason.
- Using all caps for labels by default.
- Adding labels above content that already explains itself.

Visual structure carries information. Outlines, borders, numbering, dividers, labels, and similar devices should explain hierarchy or relationships. Numbered markers belong to real sequences such as steps or timelines, not arbitrary collections.

Use motion that begins without an action sparingly and only to direct attention. One orchestrated moment lands better than scattered effects. Repeated fade-and-slide entrances across every region are a generic default. Motion that answers an action, such as opening, expanding, confirming, or changing state, is useful when it shows what changed.

Treat written content as part of the design. Use real copy from the brief. When it is missing, write plausible, specific content rather than generic filler.

## Process: plan and review

Generated interface design often clusters around the same treatments:

1. Warm cream with a high-contrast serif display face and a terracotta or clay accent.
2. Near-black with one bright acid-green or vermilion accent.
3. A broadsheet composition with hairline rules, square corners, and dense newspaper-like columns.
4. Content divided into identical rounded cards, with one corner radius and the same soft shadow at every level, plus gradient washes as decoration.
5. Template chrome that appears regardless of subject: tracked all-caps labels above every heading; metadata joined with middle dots; labels written as `WORD — fragment`; tinted near-black standing in for black; monospace type for small data labels; arrows appended to action text.

These treatments are legitimate when the brief calls for them. Where the brief defines a visual direction, follow it exactly. Where it leaves a choice open, derive that choice from the subject instead of reaching for one of these defaults.

Work in two passes. First, make a compact design plan based on the brief:

- **Color:** the core palette and the role of each color.
- **Type:** the typefaces or platform styles and their roles.
- **Layout:** the spatial concept, hierarchy, alignment, and density. Use one-sentence descriptions and small wireframes when they help compare ideas.
- **Principles:** the few rules that make this interface specific to its subject.

Second, review the plan against the brief. Check whether each open choice belongs to this product or could have come from any similar prompt. Revise generic choices and briefly state what changed and why. Then continue with the revised plan without pausing for routine confirmation.

## Restraint and self-critique

Spend boldness in one place. Let one element be memorable, keep everything around it quiet and disciplined, and remove decoration that does not serve the brief. Meet the target platform's accessibility, input, and scaling expectations as a quality floor.

Critique the interface through screenshots whenever the environment supports it. Review hierarchy, balance, density, typography, color, states, and whether the intended focal point lands. A picture is worth 1000 tokens. Before finalizing, remove one accessory.

## Writing in interfaces

Words make an interface easier to understand and use. Bring the same care and restraint to copy that you bring to spacing and color. Decide what each element needs to say and how it helps someone navigate the experience.

Write from the user's perspective. Name things in language users understand, not by how the system is built. A user manages notifications, not webhook configuration. Describe what something is or does instead of selling it. Prefer specific, legible language to cleverness.

Use active voice. An action label should say exactly what happens: `Save changes`, not `Submit`. Keep the same name for an action throughout a flow, so an action labeled `Publish` produces a confirmation that says `Published`. Consistent vocabulary helps people learn the interface.

Treat failure and empty states as moments for direction. Explain what happened and how to recover in the interface's voice. Errors do not apologize or hide behind vague language. An empty state should make the next useful action clear.

Keep the tone conversational: plain verbs, sentence case, no filler, and language matched to the brand and audience. Let each written element do one job.
