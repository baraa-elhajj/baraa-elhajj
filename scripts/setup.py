#!/usr/bin/env python3
"""Fill in your details once.

python scripts/setup.py --name "Jane Doe" --username janedoe \\
    --email jane@example.com --website janedoe.dev --linkedin janedoe
"""
import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for field in ("name", "username", "email", "website", "linkedin"):
        parser.add_argument(f"--{field}", required=True)
    args = parser.parse_args()

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    for field, value in vars(args).items():
        if field == "website":
            value = value.removeprefix("https://").removeprefix("http://")
        text = text.replace(f"YOUR_{field.upper()}", value)
    readme.write_text(text, encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "banner.py"), args.name], check=True)
    print("Done. Review README.md, then commit and push.")


if __name__ == "__main__":
    main()
