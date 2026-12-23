import unittest
from io import BytesIO
from pathlib import Path

import pandas as pd

from transform import InvalidClaims, transform

RAW = (Path(__file__).resolve().parents[1] / "sample" / "claims.csv").read_bytes()


class ClaimsTests(unittest.TestCase):
    def test_round_trip(self):
        data, stats = transform(RAW)
        self.assertEqual(stats, {"received": 7, "unique_claims": 6,
                                 "duplicates_removed": 1, "groups": 2,
                                 "approved_cents": 300000})
        result = pd.read_parquet(BytesIO(data))
        self.assertEqual(result.values.tolist(),
                         [["Auto", 3, 2, 200000], ["Health", 3, 2, 100000]])

    def test_bad_rows(self):
        for bad in (b"", RAW.replace(b"125000", b"-1"),
                    RAW.replace(b"Pending", b"Unknown"),
                    RAW.replace(b"P101", b""),
                    RAW.replace(b"C006", b"C001")):
            with self.subTest(size=len(bad)), self.assertRaises(InvalidClaims):
                transform(bad)

    def test_no_approved(self):
        _, stats = transform(RAW.replace(b"Approved", b"Pending"))
        self.assertEqual(stats["approved_cents"], 0)

