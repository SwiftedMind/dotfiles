---
name: sketch-implement-design
description: Implement UI from a Sketch document, selection, share link, or layer ID using live design data, exported assets, and visual comparison.
metadata:
  short-description: Implement Sketch designs with Sketch MCP
---

# Sketch Implement Design

Translate the requested Sketch design into idiomatic project code with faithful
layout, typography, assets, and behavior. Use structured design data and a visual
reference from the same target. Follow the project's implementation and validation
workflow; an implementation request authorizes the code work, while a design
question remains read-only.

## Resolve The Target

- Prefer an explicit share link or layer ID over the current selection. For a
  Sketch share link containing `/f/<frame-id>`, resolve that frame in the intended
  document and verify its identity.
- Proceed when an ID or a name resolves unambiguously. Ask only when the target
  is missing, multiple candidates remain, or a choice materially changes scope.
- Use the current selection when the user refers to it. If selection is empty but
  the user supplied a resolvable target, use that target directly; select it only
  when the available screenshot tool requires selection.
- Keep inspection and export separate from editing the Sketch design. Do not
  alter source layers to make the implementation easier unless requested.

## Gather Relevant Design Evidence

Use the tools exposed by the connected Sketch server and their current schemas.
Prefer purpose-built document, layer, asset, and screenshot tools when available;
use `run_code` for details or exports they cannot provide. When using the Sketch
JavaScript API, import it with `const sketch = require('sketch')`.

Capture a screenshot of the resolved target with `get_screenshot`, or
`get_selection_as_image` when that is the available interface. Inspect enough
structured data to explain the requested UI: relevant hierarchy, dimensions,
stack/resizing rules, typography, colors, effects, shared styles, and symbol
overrides. Query only the subtrees and properties needed for the change. For a
large or truncated result, get a shallow map, then inspect the relevant children.

Reuse current evidence for unchanged parts. Refresh the affected layer when the
document changes, values are uncertain, or the rendered result disagrees with
the reference. Use the server's guides or the API reference when an API detail
is unclear.

## Assets And Implementation

- Reuse matching project components and assets. Export missing icons and images
  from Sketch; do not substitute placeholders or add an icon pack without a
  reason grounded in the request.
- For `sketch.export`, provide an absolute `output` directory and an explicit
  `filename` with extension. Verify the exported files and place required assets
  in the project's normal asset location; temporary export paths must not become
  runtime dependencies.
- Map design values to existing project tokens where they match the intended
  appearance. Preserve relevant symbol overrides and layout constraints.
- Use the project's component and state patterns. The Sketch layer tree describes
  visual intent; it need not become a one-to-one code hierarchy.
- Preserve platform behavior and accessibility. Resolve routine implementation
  details autonomously; explain material design deviations caused by platform,
  accessibility, or technical constraints.

## Verify The Result

Run the project's relevant checks and inspect the rendered UI against the Sketch
reference at comparable dimensions and state. Check the changed layout,
typography, assets, and interactions, including responsive or resize behavior
when affected. Re-query the relevant design data when a mismatch needs explanation,
then correct it within scope.

Finish with the implemented result, verification performed, and any material
deviation or unverified behavior. If Sketch or runtime inspection is unavailable,
continue work supported by existing evidence and identify the exact missing
evidence; do not claim visual parity from code inspection alone.

## Connection Problems

Troubleshoot only when tools are unavailable or a call fails. Check whether the
intended document is open and the server is running via Sketch's Command Bar
(`Start MCP Server`) or Settings > General > MCP Server. Compare the server's
displayed address with the configured connection; the usual address is
`http://localhost:31126/mcp`. Retry after resolving the observed issue. Ask for
user action only when the missing document or connection cannot be resolved
with available access.

## References

- [Sketch MCP server docs](https://www.sketch.com/docs/mcp-server/): connection setup and current tool capabilities.
- [Sketch API reference](https://developer.sketch.com/reference/api/llms.txt): scripting and export details when needed.
