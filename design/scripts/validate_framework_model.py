from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

CORE_SRC = Path(__file__).resolve().parents[2] / "core" / "src"
if str(CORE_SRC) not in sys.path:
    sys.path.insert(0, str(CORE_SRC))

from framework_tools import ValidationErrorReport, load_json, validate_document


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate a semantic product-definition model against the JSON Schema and graph integrity rules."
    )
    parser.add_argument("model", help="Path to the model JSON file to validate.")
    parser.add_argument(
        "--schema",
        default="core/schema/framework-schema.schema.json",
        help="Path to the JSON Schema file. Defaults to core/schema/framework-schema.schema.json.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit a JSON report instead of human-readable text.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    schema = load_json(args.schema)
    document = load_json(args.model)

    try:
        objects, warnings = validate_document(document, schema)
    except ValidationErrorReport as exc:
        if args.json:
            print(json.dumps({"ok": False, "errors": exc.errors, "warnings": exc.warnings}, indent=2))
        else:
            print("Validation failed.")
            for error in exc.errors:
                print(f"- {error}")
            if exc.warnings:
                print("Warnings:")
                for warning in exc.warnings:
                    print(f"- {warning}")
        return 1

    if args.json:
        print(
            json.dumps(
                {
                    "ok": True,
                    "object_count": len(objects),
                    "relationship_count": len(document["relationships"]),
                    "warnings": warnings,
                },
                indent=2,
            )
        )
    else:
        print("Validation passed.")
        print(f"- Objects: {len(objects)}")
        print(f"- Relationships: {len(document['relationships'])}")
        if warnings:
            print("- Warnings:")
            for warning in warnings:
                print(f"  - {warning}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
