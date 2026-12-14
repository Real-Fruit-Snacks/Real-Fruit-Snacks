"""Build the two GitHub profile covers from a local RFS brand checkout."""

import argparse
import importlib.util
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "docs" / "assets"


def render(brand):
    script = brand / "tools" / "make-org-art.py"
    spec = importlib.util.spec_from_file_location("org_art", script)
    art = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(art)
    except SystemExit as error:
        # The shared generator reports missing fonts and tokens with sys.exit.
        raise ValueError(str(error)) from error
    with (brand / "brand" / "org.toml").open("rb") as source:
        config = tomllib.load(source)
    for theme in ("dark", "light"):
        svg = art.compose(
            art.mc.THEMES[theme],
            config,
            theme,
            art.afterglow.fragment(theme),
            1200,
            560,
            animated=True,
        )
        # Image documents do not always inherit the page's motion preference.
        # Require an explicit fragment from <picture> as well as the SVG media query.
        if not all(svg.count(rule) == 1 for rule in (".sun{", ".rfs-hrule{")):
            raise ValueError("Check the animation selectors in make-org-art.py")
        svg = svg.replace("<svg ", '<svg id="sunrise" ', 1)
        for rule in (".sun{", ".rfs-hrule{"):
            svg = svg.replace(rule, "#sunrise:target " + rule)
        yield ASSETS / f"cover-{theme}.svg", svg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brand", type=Path, help="path to a trusted rfs-brand checkout")
    parser.add_argument("--check", action="store_true", help="compare both covers without writing")
    args = parser.parse_args()
    try:
        covers = list(render(args.brand.resolve()))
        if not args.check:
            ASSETS.mkdir(parents=True, exist_ok=True)
        errors = 0
        for path, svg in covers:
            if args.check:
                if not path.exists() or path.read_text(encoding="utf-8") != svg:
                    print(f"[x] Rebuild {path.name} with art/profile.py", file=sys.stderr)
                    errors += 1
                    continue
            else:
                path.write_text(svg, encoding="utf-8", newline="\n")
            print(f"[ok] {path.name} {'matches' if args.check else 'written'}")
        return int(errors > 0)
    except (OSError, ImportError, ValueError, KeyError) as error:
        print(f"[x] Could not build the profile covers. {error}", file=sys.stderr)
        print("[i] Check the brand files and dependencies in docs/PROFILE.md.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
