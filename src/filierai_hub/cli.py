"""Command line: `filierai-hub check|generate|selfcheck|version`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import capabilities, declaration, descriptions, domain_kb, principles, selfcheck, standalone, taxonomy, traces
from .data import versions
from .report import Result, exit_code, render_text, render_yaml

USAGE_ERROR = 2


def _emit(results: list[Result], header: str, fmt: str) -> int:
    if fmt == "yaml":
        sys.stdout.write(render_yaml(results))
    else:
        sys.stdout.write(render_text(results, header))
    return exit_code(results)


def _root(value: str) -> Path:
    root = Path(value).resolve()
    if not root.is_dir():
        raise argparse.ArgumentTypeError(f"{value} is not a folder")
    return root


def _relative(value: str) -> str:
    path = Path(value)
    if path.is_absolute() or path.anchor or value.startswith(("/", "\\")) or ".." in path.parts:
        raise argparse.ArgumentTypeError(f"{value} must be a path relative to --root, inside it")
    return path.as_posix()


def cmd_check_plugin(args: argparse.Namespace) -> int:
    v = versions()
    decl, results = declaration.check(args.root)
    results += principles.check_copy(args.root, principles.DEFAULT_COPY_PATH)
    results += standalone.check(args.root, principles.DEFAULT_COPY_PATH)
    results += capabilities.check(args.root, decl)
    results += descriptions.check(args.root)
    header = f"filierai-hub {v.hub} · plugin conformance (contract {v.contract}) · {args.root}"
    return _emit(results, header, args.format)


def cmd_check_taxonomy_copy(args: argparse.Namespace) -> int:
    v = versions()
    results = taxonomy.check_copy(args.root, args.path)
    header = f"filierai-hub {v.hub} · taxonomy copy (taxonomy {v.taxonomy}) · {args.root / args.path}"
    return _emit(results, header, args.format)


def cmd_check_traces(args: argparse.Namespace) -> int:
    v = versions()
    results = traces.check(args.root, args.path)
    header = f"filierai-hub {v.hub} · execution traces (contract {v.contract}) · {args.root / args.path}"
    return _emit(results, header, args.format)


def cmd_check_domain_kb(args: argparse.Namespace) -> int:
    v = versions()
    results = domain_kb.check(args.root, args.path)
    header = f"filierai-hub {v.hub} · domain knowledge base (contract {v.contract}) · {args.root / args.path}"
    return _emit(results, header, args.format)


def cmd_generate_principles(args: argparse.Namespace) -> int:
    principles.write_copy(Path(args.out))
    print(f"wrote {args.out} (principles {versions().principles}, hub {versions().hub})")
    return 0


def cmd_generate_taxonomy(args: argparse.Namespace) -> int:
    try:
        taxonomy.write_copy(Path(args.out))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return USAGE_ERROR
    print(f"wrote {args.out} (taxonomy {versions().taxonomy}, hub {versions().hub})")
    return 0


def cmd_selfcheck(args: argparse.Namespace) -> int:
    problems = selfcheck.run(fix=args.fix)
    for p in problems:
        print(f"FAIL {p}")
    print("selfcheck: " + ("FAILED" if problems else "PASSED"))
    return 1 if problems else 0


def cmd_version(_: argparse.Namespace) -> int:
    v = versions()
    print(f"hub {v.hub}, contract {v.contract}, principles {v.principles}, taxonomy {v.taxonomy}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="filierai-hub", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("version", help="print the hub and specification versions").set_defaults(func=cmd_version)

    check = sub.add_parser("check", help="run conformance checks").add_subparsers(dest="target", required=True)
    plugin = check.add_parser("plugin", help="check a domain plugin repository")
    plugin.add_argument("--root", type=_root, default=Path.cwd(), help="plugin root (default: current folder)")
    plugin.add_argument("--format", choices=("text", "yaml"), default="text")
    plugin.set_defaults(func=cmd_check_plugin)

    copy = check.add_parser("taxonomy-copy", help="check a generated copy of the taxonomy")
    copy.add_argument("--root", type=_root, default=Path.cwd(), help="repository root (default: current folder)")
    copy.add_argument("--path", type=_relative, required=True, help="copy folder, relative to the root")
    copy.add_argument("--format", choices=("text", "yaml"), default="text")
    copy.set_defaults(func=cmd_check_taxonomy_copy)

    tr = check.add_parser("traces", help="check execution traces written by a plugin")
    tr.add_argument("--root", type=_root, default=Path.cwd(), help="repository root (default: current folder)")
    tr.add_argument("--path", type=_relative, required=True, help="trace file or folder, relative to the root")
    tr.add_argument("--format", choices=("text", "yaml"), default="text")
    tr.set_defaults(func=cmd_check_traces)

    kb = check.add_parser("domain-kb", help="check the domain knowledge base of a product")
    kb.add_argument("--root", type=_root, default=Path.cwd(), help="product root (default: current folder)")
    kb.add_argument("--path", type=_relative, default=domain_kb.DEFAULT_PATH,
                    help=f"folder of the base, relative to the root (default: {domain_kb.DEFAULT_PATH})")
    kb.add_argument("--format", choices=("text", "yaml"), default="text")
    kb.set_defaults(func=cmd_check_domain_kb)

    gen = sub.add_parser("generate", help="generate copies").add_subparsers(dest="target", required=True)
    gp = gen.add_parser("principles", help="write the principles copy for a plugin")
    gp.add_argument("--out", required=True, help=f"output file, usually {principles.DEFAULT_COPY_PATH}")
    gp.set_defaults(func=cmd_generate_principles)
    gt = gen.add_parser("taxonomy", help="write the taxonomy copy into a folder")
    gt.add_argument("--out", required=True, help="output folder; replaced if it holds a previous copy")
    gt.set_defaults(func=cmd_generate_taxonomy)

    sc = sub.add_parser("selfcheck", help="check the hub's own sources")
    sc.add_argument("--fix", action="store_true", help="regenerate the taxonomy tables first")
    sc.set_defaults(func=cmd_selfcheck)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
