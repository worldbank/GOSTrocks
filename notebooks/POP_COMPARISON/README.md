# POP_COMPARISON: Populace vs WorldPop (Kenya, 2025)

This folder contains a comparison workflow between:

- **Populace** (Planet Labs + IHME + Microsoft AI for Good)
- **WorldPop**

using H3 aggregation over Kenya and exported comparison outputs.

## Main notebook

- `POP_EXPLORE_Planet_Imagery.ipynb`
- `pop_comparison_mapping.py` (reusable mapping and H3 aggregation helpers)

The notebook:

1. Loads local 2025 Kenya rasters for WorldPop and Populace.
2. Aggregates each raster to H3 cells (levels 6 and 5) using zonal sums.
3. Creates side-by-side comparison tables.
4. Computes summary metrics (Pearson correlation, MAE, RMSE).
5. Exports an interactive HTML map and CSV outputs.

## Outputs in this folder

- `KEN_population_2025_comparison.html`
- `KEN_worldpop_2025_h3_level6.csv`
- `KEN_populace_2025_h3_level6.csv`
- `KEN_population_2025_comparison_h3_level6.csv`
- `KEN_worldpop_2025_h3_level5.csv`
- `KEN_populace_2025_h3_level5.csv`
- `KEN_population_2025_comparison_h3_level5.csv`

## Running the analysis

Run the notebook from within the `GOSTrocks` repository so the output directory auto-detection works as intended (`notebooks/POP_COMPARISON`). Keep `pop_comparison_mapping.py` alongside the notebook; it supplies the H3 aggregation and interactive map layers.

Update the two input paths in the notebook to your local data locations:

- `path_to_worldpop_data`
- `path_to_populace_data`

The workflow expects Kenya raster files named similarly to:

- `ken_pop_2025*.tif` (WorldPop)
- `KEN_2025*.tif` (Populace)
