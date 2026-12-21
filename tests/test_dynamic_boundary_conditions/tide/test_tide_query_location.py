# -*- coding: utf-8 -*-
"""Tests for tide_query_location."""

import unittest

import geopandas as gpd
import shapely

from eddie.digitaltwin.working_crs import to_working_crs_rectangle
from eddie_floodresilience.dynamic_boundary_conditions.tide import tide_query_location


class TestGetCatchmentBoundaryInfo(unittest.TestCase):
    """Boundary segments are identified for rectangles in any CRS, and rejected when not axis-aligned."""

    def test_rectangle_in_utm(self):
        """A rectangle in a UTM working CRS (not 2193) is classified."""
        aoi = gpd.GeoDataFrame(geometry=[shapely.box(171.0, -43.9, 171.2, -43.7)], crs=4326)
        catchment = to_working_crs_rectangle(aoi)
        self.assertNotEqual(catchment.crs.to_epsg(), 2193)
        info = tide_query_location.get_catchment_boundary_info(catchment)
        self.assertEqual(sorted(info["line_position"]), ["bot", "left", "right", "top"])

    def test_rectangle_in_geographic_crs(self):
        """A rectangle in EPSG:4326 is classified."""
        catchment = gpd.GeoDataFrame(geometry=[shapely.box(171.0, -43.9, 171.2, -43.7)], crs=4326)
        info = tide_query_location.get_catchment_boundary_info(catchment)
        self.assertEqual(sorted(info["line_position"]), ["bot", "left", "right", "top"])

    def test_positions_match_geometry(self):
        """Each position's line is on the matching side."""
        catchment = gpd.GeoDataFrame(geometry=[shapely.box(0, 0, 10, 5)], crs=2193)
        info = tide_query_location.get_catchment_boundary_info(catchment).set_index("line_position")
        self.assertEqual(info.loc["left", "boundary"].bounds, (0, 0, 0, 5))
        self.assertEqual(info.loc["right", "boundary"].bounds, (10, 0, 10, 5))
        self.assertEqual(info.loc["bot", "boundary"].bounds, (0, 0, 10, 0))
        self.assertEqual(info.loc["top", "boundary"].bounds, (0, 5, 10, 5))

    def test_rotated_quadrilateral_raises(self):
        """The skewed quadrilateral produced by reprojecting a UTM rectangle to 2193 is rejected clearly."""
        skewed = shapely.from_wkt(
            "POLYGON ((1577755.83 5192503.74, 1577594.94 5199210.85, 1568644.17 5198996.26, "
            "1568805.07 5192288.91, 1577755.83 5192503.74))")
        with self.assertRaises(ValueError):
            tide_query_location.get_catchment_boundary_info(gpd.GeoDataFrame(geometry=[skewed], crs=2193))


if __name__ == "__main__":
    unittest.main()
