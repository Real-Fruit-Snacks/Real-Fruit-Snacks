# GitHub profile artwork

The [profile](https://github.com/Real-Fruit-Snacks) uses the Afterglow landscape
from [RFS 3.3](https://real-fruit-snacks.github.io/rfs-brand/#art-covers).
At widths up to 700 px the valley fills the frame. On wider screens the
wordmark sits beside it. Both versions are 1200 × 560 with dark and light
editions, a single sunrise and a matching still. The images need no external
fonts or scripts.

## Build the covers

Use Python 3.13 in a virtual environment. Run these commands from the profile
repository root. The [profile workflow](../.github/workflows/check.yml)
uses the same [brand revision](https://github.com/Real-Fruit-Snacks/rfs-brand/tree/8d1da08c6de3d62457bf8ce07074a77afa383797).

1. Clone the brand repository into a local folder with
   `git clone --filter=blob:none --no-checkout https://github.com/Real-Fruit-Snacks/rfs-brand.git brand-source`.
2. Select the generator, fonts, settings and color tokens with
   `git -C brand-source sparse-checkout set --no-cone /tools/ /brand/org.toml /brand/tokens/rfs.tokens.json`.
3. Check out the pinned files with
   `git -C brand-source checkout --detach 8d1da08c6de3d62457bf8ce07074a77afa383797`.
4. Install the rendering dependencies with `python -m pip install -r art/requirements.txt`.
5. Verify the artwork with `python art/profile.py brand-source --check`.

The check compares four SVGs and their four PNG stills, then confirms that
the README references all eight files. It does not change the repository.
To regenerate them, run `python art/profile.py brand-source` and review
the files in `docs/assets`.
Keep the brand checkout local. When changing the brand revision, update this guide
and the workflow together.

## Check the result

- Preview the [README](../README.md) in light and dark themes at phone and desktop widths.
- With normal motion the sun and rings rise together while the reflection
  brightens. The scene settles after 1.22 seconds.
  Only the `#sunrise` image URL enables the animation. Readers who
  prefer reduced motion get the matching PNG. An image viewer that ignores
  the fragment displays the final frame immediately.
- For the repository’s social preview, use the
  [1280 × 640 still](https://github.com/Real-Fruit-Snacks/rfs-brand/blob/8d1da08c6de3d62457bf8ce07074a77afa383797/brand/social/rfs-social-org-dark-1280x640.png).
  Check the crop at 400 px wide after replacing it in GitHub settings.

The [tool catalog](https://real-fruit-snacks.github.io/) owns the full index.
Keep the profile examples short and link to the project pages so platform
requirements and downloads stay with each project.
