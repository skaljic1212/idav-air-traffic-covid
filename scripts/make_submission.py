"""Pack the project into a ZIP for submission.

By default the large data files are left out (raw files are on Zenodo and
data/processed is rebuilt by 02_data_cleaning.ipynb), which keeps the ZIP
around 60 MB instead of 1.5 GB.

Usage:
  python scripts/make_submission.py               # without data/
  python scripts/make_submission.py --with-data   # everything
"""
import argparse
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # project root (this file is in scripts/)
SKIP_DIRS = {".ipynb_checkpoints", "__pycache__", ".git", ".venv"}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--with-data", action="store_true")
    parser.add_argument("--out", default=str(ROOT.parent / "IDAV_submission.zip"))
    args = parser.parse_args()
    out = Path(args.out).resolve()
    files = []
    for path in sorted(ROOT.rglob("*")):
        rel = path.relative_to(ROOT)
        if not path.is_file() or path.resolve() == out or SKIP_DIRS & set(rel.parts) or rel.name == ".DS_Store":
            continue
        if rel.parts[0] == "data" and not args.with_data:
            continue
        files.append((path, rel))
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for path, rel in files:
            archive.write(path, Path("IDAV_project") / rel)
    print(f"{out} · {len(files)} files · {out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
