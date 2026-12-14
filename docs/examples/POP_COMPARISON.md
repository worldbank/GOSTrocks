# POP_COMPARISON example

This example documents a Kenya 2025 population comparison between Populace and WorldPop using H3 aggregation.

## Analysis assets

- Notebook: [POP_EXPLORE_Planet_Imagery.ipynb](https://github.com/worldbank/GOSTrocks/blob/main/notebooks/POP_COMPARISON/POP_EXPLORE_Planet_Imagery.ipynb)
- Folder README: [README.md](https://github.com/worldbank/GOSTrocks/blob/main/notebooks/POP_COMPARISON/README.md)

## Generated outputs

- Interactive map: `KEN_population_2025_comparison.html`
- H3 level 6 outputs:
  - `KEN_worldpop_2025_h3_level6.csv`
  - `KEN_populace_2025_h3_level6.csv`
  - `KEN_population_2025_comparison_h3_level6.csv`
- H3 level 5 outputs:
  - `KEN_worldpop_2025_h3_level5.csv`
  - `KEN_populace_2025_h3_level5.csv`
  - `KEN_population_2025_comparison_h3_level5.csv`

## Nairobi-area maps

These H3 level 6 maps show cells whose centers are within approximately 80 km of Nairobi. Differences are Populace minus WorldPop.

![Nairobi-area population difference between Populace and WorldPop](../../notebooks/POP_COMPARISON/KEN_population_2025_comparison_nairobi_static.png)

The percentage map uses WorldPop as the baseline, excludes cells below one person, and clips the displayed scale to ±200%.

![Nairobi-area percentage difference relative to WorldPop](../../notebooks/POP_COMPARISON/KEN_population_2025_comparison_nairobi_pct_change_static.png)

The following maps show the source raster values on linear, separately scaled color ranges; the colors are not directly comparable between datasets.

![Raw WorldPop and Populace raster values around Nairobi](../../notebooks/POP_COMPARISON/KEN_worldpop_vs_populace_nairobi_raw_raster_side_by_side.png)

## Interactive map

Open the generated map directly from the repository:
[KEN_population_2025_comparison.html](https://github.com/worldbank/GOSTrocks/blob/main/notebooks/POP_COMPARISON/KEN_population_2025_comparison.html).
