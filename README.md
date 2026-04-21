# AGEP2 ILO Generator

Static revision site for Bristol veterinary medicine AGEP Year 2 ILOs.

## Use online

Open the published site on GitHub Pages once enabled for this repository.

## Local use

Open `index.html` in a browser.

## Refresh the dataset

1. Update the source Word document.
2. Run `generate-ilos-site.ps1`.
3. If needed, run `patch_live_quizzes.py` to apply the live quiz repairs.
4. Refresh the page.

## Main files

- `index.html`: site shell
- `app.js`: client logic
- `ilos-data.js`: generated dataset used by the browser
- `generate-ilos-site.ps1`: importer/generator
- `patch_live_quizzes.py`: quiz cleanup and rebuild patcher
