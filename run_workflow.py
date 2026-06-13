"""Command-line entrypoint to run the workflow on a contacts JSON file.

Usage:
    python run_workflow.py --input app/data/test_contacts.json --output out.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from app.graph import run_workflow
from app.utils.logger import get_logger

log = get_logger(__name__)


def _load_contacts(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = [data]
    if not isinstance(data, list):
        raise SystemExit("Input JSON must be a list of contacts or a single contact")
    return data


def main():
    parser = argparse.ArgumentParser(description="Run the gift recommendation workflow.")
    parser.add_argument("--input", "-i", required=True, help="Path to contacts JSON file")
    parser.add_argument(
        "--output",
        "-o",
        default="output.json",
        help="Where to write the final bundles (default: output.json)",
    )
    args = parser.parse_args()

    contacts = _load_contacts(Path(args.input))
    log.info("Loaded %d contact(s) from %s", len(contacts), args.input)

    bundles = []
    for contact in contacts:
        log.info("Processing %s", contact.get("name"))
        try:
            bundle = run_workflow(contact)
        except Exception as exc:
            log.error("Workflow failed for %s: %s", contact.get("name"), exc)
            bundle = {
                "contact_name": contact.get("name"),
                "error": str(exc),
            }
        bundles.append(bundle)

    out_path = Path(args.output)
    out_path.write_text(json.dumps(bundles, indent=2, ensure_ascii=False), encoding="utf-8")
    log.info("Wrote %d bundle(s) to %s", len(bundles), out_path.resolve())
    print(json.dumps(bundles, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    sys.exit(main())
