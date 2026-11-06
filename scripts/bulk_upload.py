"""Upload every invoice in a folder to the OCR service.

Usage: python scripts/bulk_upload.py ./inbox --url http://localhost:8000
"""
import argparse
import os
import pathlib
import sys

import requests


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("folder")
    parser.add_argument("--url", default="http://localhost:8000")
    parser.add_argument("--vendor-hint")
    args = parser.parse_args()

    api_key = os.environ.get("INVOICE_OCR_API_KEY", "")
    folder = pathlib.Path(args.folder)
    ok = failed = 0
    for path in sorted(folder.iterdir()):
        if not path.is_file():
            continue
        with path.open("rb") as fh:
            resp = requests.post(
                f"{args.url}/invoices",
                files={"file": (path.name, fh)},
                params={"vendor_hint": args.vendor_hint} if args.vendor_hint else None,
                headers={"X-API-Key": api_key},
                timeout=60,
            )
        if resp.status_code == 202:
            ok += 1
            print(f"queued  {path.name} -> {resp.json()['id']}")
        else:
            failed += 1
            print(f"FAILED  {path.name}: {resp.status_code} {resp.text[:120]}", file=sys.stderr)
    print(f"{ok} queued, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
