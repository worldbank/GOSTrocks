import math

import folium
import h3
import numpy as np
import pandas as pd
import rasterio
from branca.colormap import LinearColormap
from pyproj import Transformer
from rasterio.features import geometry_mask
from rasterio.windows import Window, from_bounds
from rasterio.warp import transform_bounds
from shapely.geometry import Polygon, box, mapping
from shapely.ops import transform as transform_geometry


def raster_to_h3_population(raster_path: str, resolution: int) -> pd.DataFrame:
    """Sum source raster pixels inside each H3 polygon using zonal statistics."""
    records = []
    with rasterio.open(raster_path) as src:
        if src.crs is None:
            raise ValueError(f"Raster has no CRS: {raster_path}")

        west, south, east, north = transform_bounds(
            src.crs, "EPSG:4326", *src.bounds, densify_pts=21
        )
        raster_coverage = {
            "type": "Polygon",
            "coordinates": [[
                [west, south], [east, south], [east, north],
                [west, north], [west, south],
            ]],
        }
        cells = set(h3.geo_to_cells(raster_coverage, resolution))
        for cell in tuple(cells):
            cells.update(h3.grid_disk(cell, 1))

        to_raster_crs = Transformer.from_crs(
            "EPSG:4326", src.crs, always_xy=True
        ).transform
        raster_extent = box(*src.bounds)

        for cell in cells:
            boundary = h3.cell_to_boundary(cell)
            polygon = Polygon([(lng, lat) for lat, lng in boundary])
            raster_polygon = transform_geometry(to_raster_crs, polygon)
            if not raster_polygon.intersects(raster_extent):
                continue

            raw_window = from_bounds(*raster_polygon.bounds, transform=src.transform)
            col_start = max(0, math.floor(raw_window.col_off))
            row_start = max(0, math.floor(raw_window.row_off))
            col_stop = min(src.width, math.ceil(raw_window.col_off + raw_window.width))
            row_stop = min(src.height, math.ceil(raw_window.row_off + raw_window.height))
            if col_start >= col_stop or row_start >= row_stop:
                continue

            window = Window(
                col_start, row_start, col_stop - col_start, row_stop - row_start
            )
            values = src.read(1, window=window, masked=True)
            inside = geometry_mask(
                [mapping(raster_polygon)],
                out_shape=values.shape,
                transform=src.window_transform(window),
                all_touched=False,
                invert=True,
            )
            valid = inside & ~np.ma.getmaskarray(values)
            data = np.ma.getdata(values)
            valid &= np.isfinite(data)
            population = float(data[valid].sum(dtype=np.float64))

            records.append({
                "h3": cell,
                "population": population,
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[(lng, lat) for lat, lng in boundary]],
                },
            })
    return pd.DataFrame(records)


def add_h3_layer(
    map_object: folium.Map,
    frame: pd.DataFrame,
    value_column: str,
    name: str,
    color_ramp,
) -> None:
    """Add an H3 choropleth layer with a log-scaled legend."""
    minimum = float(frame[value_column].min())
    maximum = float(frame[value_column].max())
    if minimum == maximum:
        maximum = minimum + 1
    log_index = np.expm1(
        np.linspace(np.log1p(minimum), np.log1p(maximum), len(color_ramp.colors))
    )
    color_scale = LinearColormap(
        colors=color_ramp.colors,
        index=log_index.tolist(),
        vmin=minimum,
        vmax=maximum,
        caption=f"{name} population (log scale)",
    )
    color_scale.add_to(map_object)

    features = []
    for _, row in frame.iterrows():
        features.append({
            "type": "Feature",
            "properties": {"h3": row["h3"], value_column: float(row[value_column])},
            "geometry": row["geometry"],
        })

    folium.GeoJson(
        {"type": "FeatureCollection", "features": features},
        name=name,
        style_function=lambda feature: {
            "fillColor": color_scale(feature["properties"][value_column]),
            "color": "#333333",
            "weight": 0.25,
            "fillOpacity": 0.55,
            "opacity": 0.6,
        },
        tooltip=folium.GeoJsonTooltip(
            fields=["h3", value_column],
            aliases=["H3", "Population"],
            localize=True,
        ),
    ).add_to(map_object)


def add_difference_layer(
    map_object: folium.Map,
    difference_frame: pd.DataFrame,
    value_column: str = "difference_populace_minus_worldpop",
) -> None:
    """Add the Populace-minus-WorldPop difference layer to a folium map."""
    difference_limit = float(difference_frame[value_column].abs().max())
    if difference_limit == 0:
        difference_limit = 1

    difference_scale = LinearColormap(
        colors=["red", "white", "blue"],
        index=[-difference_limit, 0, difference_limit],
        vmin=-difference_limit,
        vmax=difference_limit,
        caption="Population difference (Populace - WorldPop)",
    )
    difference_scale.add_to(map_object)

    features = [
        {
            "type": "Feature",
            "properties": {
                "h3": row["h3"],
                "difference": float(row[value_column]),
            },
            "geometry": row["geometry"],
        }
        for _, row in difference_frame.iterrows()
    ]

    folium.GeoJson(
        {"type": "FeatureCollection", "features": features},
        name="Population difference (Populace - WorldPop)",
        style_function=lambda feature: {
            "fillColor": difference_scale(feature["properties"]["difference"]),
            "color": "#333333",
            "weight": 0.25,
            "fillOpacity": 0.65,
            "opacity": 0.6,
        },
        tooltip=folium.GeoJsonTooltip(
            fields=["h3", "difference"],
            aliases=["H3", "Populace - WorldPop"],
            localize=True,
        ),
    ).add_to(map_object)
