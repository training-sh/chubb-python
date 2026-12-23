from pathlib import Path

import pandas as pd

expected = pd.DataFrame({
    "claim_type": ["Auto", "Health"],
    "claim_count": [3, 3],
    "approved_count": [2, 2],
    "approved_cents": [200000, 100000]
})
for mode in ("sas", "identity"):
    path = Path(f"claims-{mode}.parquet")
    actual = pd.read_parquet(path, engine="pyarrow")
    pd.testing.assert_frame_equal(actual, expected, check_dtype=False)
    print(path, "verified")
    print(actual.to_string(index=False))
