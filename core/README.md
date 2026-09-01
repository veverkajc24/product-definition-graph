# Core

The stable foundation of the Software Product Definition Framework.

- `schema/` contains the normative human-readable definition and the machine-readable JSON Schema.
- `src/` contains shared Python logic for loading canonical models, enforcing graph integrity rules, and assembling projections. Module-specific command line tools consume this library rather than duplicating framework rules.

Core deliberately contains no product-specific examples, presentation code, or idea-authoring workflow. Those concerns belong in sibling modules.
