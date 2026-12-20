"""Build a compatible working tree for the frozen experiment protocols."""
import argparse
import filecmp
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
HOME = ROOT / ".workbench"


def layout():
    # Historical protocols hash the original files and open paths relative to cwd.
    for folder in ("src", "scripts", "tests"):
        for source in sorted((ROOT / folder).glob("*/*.py")):
            yield source, Path(source.name)
    for folder in ("config", "scripts/windows"):
        for source in sorted((ROOT / folder).glob("*")):
            if source.is_file() and not source.name.startswith("."):
                yield source, Path(source.name)
    for name in ("README.md", ".env.example", "requirements.txt", "docs/STATUS.md"):
        yield ROOT / name, Path(name).name
    for folder in ("web", "docs", "server", "output"):
        base = ROOT / folder
        for source in sorted(base.rglob("*")):
            rel = source.relative_to(base)
            if any(part.startswith(".") or part in ("local", "raw", "node_modules", "__pycache__")
                   for part in rel.parts):
                continue
            if source.is_file():
                yield source, rel if folder == "web" else source.relative_to(ROOT)


def build():
    files = {}
    for source, rel in layout():
        target = HOME / rel
        if target in files:
            raise ValueError(f"Duplicate path {rel}: {files[target]} and {source}")
        files[target] = source
    for target, source in files.items():
        # Seed archived data only once. Never roll back local experiment results.
        if target.exists() and (target.relative_to(HOME).parts[0] == "output"
                                or filecmp.cmp(source, target, shallow=False)):
            continue
        target.parent.mkdir(exist_ok=True, parents=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as tmp:
            staging = Path(tmp.name)
        try:
            shutil.copyfile(source, staging)
            staging.replace(target)
        finally:
            staging.unlink(missing_ok=True)
    return {p.stem: p for p in files if p.parent == HOME and p.suffix == ".py"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["build", "list", "serve", "run"])
    parser.add_argument("args", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    programs = build()
    if args.command == "build":
        print(f"Ready: {HOME} ({len(programs)} Python entry points and modules)")
        return 0
    if args.command == "list":
        print("\n".join(sorted(programs)))
        return 0
    if args.command == "serve":
        name = "v3_store"
    elif args.args:
        name = args.args.pop(0).removesuffix(".py")
    else:
        parser.error("Expected a script name, e.g. python lab.py run release pages")
    if name not in programs:
        parser.error(f"Unknown script: {name}. See python lab.py list")
    python = HOME / ".lab" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    return subprocess.call([python if python.is_file() else sys.executable, programs[name], *args.args],
                           cwd=HOME, env={**os.environ, "PYTHONUTF8": "1"})


if __name__ == "__main__":
    sys.exit(main())
