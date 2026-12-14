# GitHub profile artwork

The [profile](https://github.com/Real-Fruit-Snacks) uses the Afterglow landscape
and the Real-Fruit-Snacks wordmark. The two 1200 × 560 covers contain outlined
lettering. They need no web fonts, scripts or external image requests.

## Build the covers

Use Python 3.13 in a virtual environment. Run these commands from the profile
repository root. The [profile workflow](../.github/workflows/check.yml)
uses the same [brand revision](https://github.com/Real-Fruit-Snacks/rfs-brand/tree/d2ef44bb612369c529de9ee9b457629ae8a82260).

1. Clone the brand repository into a local folder with
   `git clone --filter=blob:none --no-checkout https://github.com/Real-Fruit-Snacks/rfs-brand.git brand-source`.
2. Select the generator, fonts, settings and color tokens with
   `git -C brand-source sparse-checkout set --no-cone /tools/ /brand/org.toml /brand/tokens/rfs.tokens.json`.
3. Check out the pinned files with
   `git -C brand-source checkout --detach d2ef44bb612369c529de9ee9b457629ae8a82260`.
4. Install the two dependencies with `python -m pip install -r art/requirements.txt`.
5. Verify the artwork with `python art/profile.py brand-source --check`.

The check compares both SVGs without writing. To update them, run
`python art/profile.py brand-source` and review the two files in `docs/assets`.
Keep the brand checkout local. When changing the brand revision, update this guide
and the workflow together.

## Check the result

- Preview the [README](../README.md) in light and dark themes at phone and desktop widths.
- With normal motion the sun rises once and settles in 1.22 seconds.
  Only the `#sunrise` image URL enables the animation. With reduced motion
  or an image reader that omits the fragment, the finished artwork appears immediately.
- For the repository’s social preview, use the
  [1280 × 640 still](https://github.com/Real-Fruit-Snacks/rfs-brand/blob/d2ef44bb612369c529de9ee9b457629ae8a82260/brand/social/rfs-social-org-dark-1280x640.png).
  Check the crop at 400 px wide after replacing it in GitHub settings.

The [tool catalog](https://real-fruit-snacks.github.io/) owns the full index.
Keep the profile examples short and link to the project pages so platform
requirements and downloads stay with each project.
