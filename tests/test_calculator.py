import unittest
from dim_weight_calculator import analyze_shipment, calc_dim_weight, find_best_rsc_box, recommend_ect


class TestDimWeightCalculator(unittest.TestCase):
    def test_ups_dim_139(self):
        # 12 x 12 x 12 = 1728 / 139 = 12.43 -> 13 lb
        self.assertEqual(calc_dim_weight(12, 12, 12, 139), 13)

    def test_usps_under_cubic_foot(self):
        # 12 x 12 x 12 = 1728 cu in -> USPS DIM does not apply (<= 1728)
        self.assertEqual(calc_dim_weight(12, 12, 12, 166), 0)

    def test_usps_over_cubic_foot(self):
        # 16 x 12 x 12 = 2304 / 166 = 13.87 -> 14 lb
        self.assertEqual(calc_dim_weight(16, 12, 12, 166), 14)

    def test_ect_recommendations(self):
        self.assertEqual(recommend_ect(20, 12, 12, 12)["recommended_ect"], "32 ECT")
        self.assertEqual(recommend_ect(80, 18, 18, 16)["recommended_ect"], "44 ECT")
        self.assertEqual(recommend_ect(105, 24, 20, 16)["recommended_ect"], "48 ECT")

    def test_analyze_and_box_finder(self):
        res = analyze_shipment(16, 12, 8, 5.5, carrier="fedex")
        self.assertEqual(res["dim_weight_lb"], 12)
        self.assertEqual(res["billed_by"], "DIM")
        boxes = find_best_rsc_box(10, 8, 6, 10, padding_in=1.0)
        self.assertTrue(len(boxes) > 0)
        self.assertEqual(boxes[0]["sku_size"], "12x10x8")


if __name__ == "__main__":
    unittest.main()
