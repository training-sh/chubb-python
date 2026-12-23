from io import BytesIO

import pandas as pd


class InvalidClaims(ValueError):
    pass


def transform(raw: bytes):
    try:
        df = pd.read_csv(BytesIO(raw), dtype="string", keep_default_na=False,
                         encoding="utf-8-sig", skip_blank_lines=False)
    except (ValueError, UnicodeError) as exc:
        raise InvalidClaims("Expected UTF-8 CSV.") from exc

    columns = ["claim_id", "policy_id", "claim_type", "status", "amount_cents"]
    if list(df.columns) != columns or df.empty or not isinstance(df.index, pd.RangeIndex):
        raise InvalidClaims("Check the header, row width and input rows.")
    for col in columns:
        df[col] = df[col].str.strip()
    if df.isna().any().any() or df.eq("").any().any():
        raise InvalidClaims("Missing claim fields.")
    if not df.status.isin(["Approved", "Pending", "Rejected"]).all():
        raise InvalidClaims("Unknown claim status.")
    if not df.amount_cents.str.fullmatch(r"[0-9]{1,10}").all():
        raise InvalidClaims("Expected nonnegative integer cents, up to ten digits.")

    received = len(df)
    df["amount_cents"] = df.amount_cents.astype("int64")
    df = df.drop_duplicates()
    if df.claim_id.duplicated().any():
        raise InvalidClaims("Conflicting versions of a claim ID.")

    df["approved_cents"] = df.amount_cents.where(df.status.eq("Approved"), 0)
    df["approved"] = df.status.eq("Approved").astype("int64")
    summary = (df.groupby("claim_type", as_index=False, sort=True)
               .agg(claim_count=("claim_id", "size"),
                    approved_count=("approved", "sum"),
                    approved_cents=("approved_cents", "sum")))
    output = summary.to_parquet(index=False, engine="pyarrow", compression="snappy")
    return output, {
        "received": received, "unique_claims": len(df),
        "duplicates_removed": received - len(df), "groups": len(summary),
        "approved_cents": int(summary.approved_cents.sum())
    }
