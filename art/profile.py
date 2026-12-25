"""Build responsive GitHub profile covers from a local RFS brand checkout."""

import argparse
import importlib.util
import io
import sys
import tomllib
from pathlib import Path
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parent / "docs" / "assets"


def landscape(art, theme):
    """Raise the disc and rings together and fade in the glints below them."""
    scene = art.afterglow.fragment(theme)
    rings = '<g fill="none" stroke="#FFE0AD" stroke-width="1.5">'
    if scene.count(rings) != 1 or scene.count('fill="url(#wake)"') != 1:
        raise ValueError("Check the Afterglow ring and reflection geometry")
    return scene.replace(rings, '<g class="rings" ' + rings[3:]).replace(
        'fill="url(#wake)"', 'class="reflection" fill="url(#wake)"'
    )


def still(svg):
    """Rasterize the settled frame. Quality 90 keeps the thin contour lines."""
    import resvg_py
    from PIL import Image

    png = resvg_py.svg_to_bytes(svg_string=svg, skip_system_fonts=True)
    with Image.open(io.BytesIO(bytes(png))) as image:
        if image.size != (1200, 560):
            raise ValueError(f"Expected a 1200 × 560 frame, got {image.size}")
        output = io.BytesIO()
        image.save(output, "WEBP", quality=90, method=6)
    return output.getvalue()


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
        scene = landscape(art, theme)
        svg = art.compose(
            art.mc.THEMES[theme],
            config,
            theme,
            scene,
            1200,
            560,
            animated=True,
        )
        # Ease the mountains in behind the wordmark. A two-stop opacity mask
        # leaves a visible vertical edge in WebKit at smaller profile widths.
        start = '<linearGradient id="horizon-fade"><stop offset="0.4000" stop-color="white" stop-opacity="0"/>'
        if svg.count(start) != 1:
            raise ValueError("Check the wordmark mask in make-org-art.py")
        fade = ((.43, .035), (.47, .15), (.52, .4), (.56, .8))
        svg = svg.replace(start, start + "".join(
            f'<stop offset="{x}" stop-color="white" stop-opacity="{opacity}"/>'
            for x, opacity in fade
        ))

        # Require both the motion preference and a deliberate #sunrise fragment.
        if not all(svg.count(rule) == 1 for rule in (".sun{", ".rfs-hrule{", "@keyframes sweep")):
            raise ValueError("Check the animation selectors in make-org-art.py")
        svg = svg.replace(".sun{", "#sunrise:target .rings,#sunrise:target .sun{")
        svg = svg.replace(".rfs-hrule{", "#sunrise:target .rfs-hrule{")
        svg = svg.replace("@keyframes sweep", (
            "@keyframes glint{from{opacity:.16}to{opacity:1}}"
            "#sunrise:target .reflection,#sunrise:target .water0,#sunrise:target .water1"
            f"{{animation:glint 1220ms {art.mc.EASE} both}}"
            "@keyframes sweep"
        ))

        # Keep the whole valley at phone widths. The README heading supplies the name.
        # Share one timing definition so both sizes settle on the same frame.
        style = svg.split("<style>", 1)[1].split("</style>", 1)[0]
        compact = art.wrap_svg(
            1200, 560, "Afterglow over an alpine lake",
            '<clipPath id="c"><rect width="1200" height="560" rx="12"/></clipPath>',
            f'<g transform="translate(0 -20) scale(.75)">{scene}</g>',
            style,
        )
        for stem, image in (("cover", svg), ("valley", compact)):
            image = image.replace("<svg ", '<svg id="sunrise" ', 1)
            # Every <picture> source must reserve the same space on GitHub.
            root = ElementTree.fromstring(image)
            if (root.get("width"), root.get("height"), root.get("viewBox")) != (
                "1200", "560", "0 0 1200 560"
            ):
                raise ValueError(f"Expected a 1200 × 560 frame for {stem}-{theme}.svg")
            yield ASSETS / f"{stem}-{theme}.svg", image.encode("utf-8")
            yield ASSETS / f"{stem}-{theme}.webp", still(image)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brand", type=Path, help="path to a trusted rfs-brand checkout")
    parser.add_argument("--check", action="store_true", help="compare the covers and stills without writing")
    args = parser.parse_args()
    try:
        covers = list(render(args.brand.resolve()))
        if not args.check:
            ASSETS.mkdir(parents=True, exist_ok=True)
        readme = (HERE.parent / "README.md").read_text(encoding="utf-8") if args.check else ""
        errors = 0
        for path, data in covers:
            if args.check:
                url = f"docs/assets/{path.name}" + ("#sunrise" if path.suffix == ".svg" else "")
                if f'srcset="{url}"' not in readme:
                    print(f"[x] Missing README source for {path.name}", file=sys.stderr)
                    errors += 1
                if not path.exists() or path.read_bytes() != data:
                    print(f"[x] Rebuild {path.name} with art/profile.py", file=sys.stderr)
                    errors += 1
                    continue
            else:
                path.write_bytes(data)
            print(f"[ok] {path.name} {'matches' if args.check else 'written'}")
        return int(errors > 0)
    except (OSError, ImportError, ValueError, KeyError, ElementTree.ParseError) as error:
        print(f"[x] Could not build the profile covers. {error}", file=sys.stderr)
        print("[i] Check the brand files and dependencies in docs/PROFILE.md.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
