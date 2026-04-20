from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from framework_tools import (
    ValidationErrorReport,
    build_builder_view_projection,
    load_json,
    validate_document,
    write_json,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compile a canonical product-definition model into the primary builder-view projection."
    )
    parser.add_argument("model", help="Path to the model JSON file to compile.")
    parser.add_argument(
        "--schema",
        default="docs/framework-schema.schema.json",
        help="Path to the JSON Schema file. Defaults to docs/framework-schema.schema.json.",
    )
    parser.add_argument(
        "--output",
        help="Optional path for the projected builder-view JSON. Defaults to stdout.",
    )
    parser.add_argument(
        "--skip-validation",
        action="store_true",
        help="Skip validation before projection. Not recommended.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    document = load_json(args.model)

    if not args.skip_validation:
        schema = load_json(args.schema)
        try:
            validate_document(document, schema)
        except ValidationErrorReport as exc:
            print("Projection aborted because validation failed.", file=sys.stderr)
            for error in exc.errors:
                print(f"- {error}", file=sys.stderr)
            if exc.warnings:
                print("Warnings:", file=sys.stderr)
                for warning in exc.warnings:
                    print(f"- {warning}", file=sys.stderr)
            return 1

    projection = build_builder_view_projection(document)

    if args.output:
        write_json(args.output, projection)
    else:
        print(json.dumps(projection, indent=2))

    return 0


if __name__ == "__main__":
    sys.exit(main())
