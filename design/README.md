# Design

Tools and guidance for creating, reviewing, and validating a canonical product definition.

## Validate a model

```bash
python design/scripts/validate_framework_model.py examples/example-golf-league-manager-model.json
```

The validator checks JSON Schema compliance and graph integrity, including object and step references, relationship type compatibility, derived-model consistency, and decision resolution rules.

Future AI-assisted ideation and framework-integrity tools belong in this module. Shared framework rules remain in `core/`.
