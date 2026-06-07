"""CSV reading, filtering, and cleaning utilities."""

import pandas as pd
from pathlib import Path


def read_mutations_csv(csv_path: Path) -> pd.DataFrame:
    """Read the raw mutations CSV."""
    return pd.read_csv(csv_path, sep=";", decimal=".", na_values=["nan", "None"])


def read_mutations_from_dir(dir_path: Path) -> pd.DataFrame:
    """Read and concatenate all CSV files from a directory (e.g. data-dvf/)."""
    csv_files = sorted(dir_path.glob("*.csv"))
    if not csv_files:
        print(f"⚠️  No CSV files found in {dir_path}")
        return pd.DataFrame()

    dfs = []
    for fpath in csv_files:
        df = pd.read_csv(fpath, sep=";", decimal=".", na_values=["nan", "None"])
        dfs.append(df)
        print(f"   → Read {fpath.name}: {len(df)} rows")

    df_concat = pd.concat(dfs, ignore_index=True)
    print(f"   → Total: {len(df_concat)} rows from {len(csv_files)} files")
    return df_concat


def filter_appartements(df: pd.DataFrame) -> pd.DataFrame:
    """Keep only rows where type_local == 'Appartement'."""
    return df[df["type_local"] == "Appartement"].copy()


def write_filtered_csv(df: pd.DataFrame, output_path: Path) -> None:
    """Write the filtered (apartment-only) CSV."""
    df.to_csv(output_path, sep=";", index=False)
    print(f"✅ Filtered CSV saved to {output_path} ({len(df)} rows)")


def read_filtered_csv(csv_path: Path) -> pd.DataFrame:
    """Read the filtered apartments CSV and compute price/m² + address."""
    df = pd.read_csv(csv_path, sep=";", decimal=".", na_values=["nan", "None"])

    # Drop rows with missing or invalid surface / price
    df.dropna(subset=["surface_reelle_bati", "valeur_fonciere"], inplace=True)
    df = df[(df["surface_reelle_bati"] > 0) & (df["valeur_fonciere"] > 0)]

    # Compute price per m²
    df["prix_m2"] = df["valeur_fonciere"] / df["surface_reelle_bati"]

    # Build a readable address
    df["adresse"] = (
        df["adresse_numero"].fillna("").astype(str)
        + " "
        + df["adresse_suffixe"].fillna("").astype(str)
        + " "
        + df["adresse_nom_voie"].fillna("").astype(str)
    ).str.strip()

    return df


def remove_outliers(df: pd.DataFrame, max_price_m2: float = 20_000) -> pd.DataFrame:
    """Remove rows where price/m² exceeds the given threshold."""
    return df[df["prix_m2"] <= max_price_m2].copy()


def write_cleaned_csv(df: pd.DataFrame, output_path: Path) -> None:
    """Write the cleaned (outlier-free) CSV."""
    df.to_csv(output_path, sep=";", index=False)
    print(f"✅ Cleaned CSV saved to {output_path} ({len(df)} rows)")


def read_cleaned_csv(csv_path: Path) -> pd.DataFrame:
    """Read the cleaned CSV (same columns, price/m² and address already computed)."""
    return pd.read_csv(csv_path, sep=";", decimal=".", na_values=["nan", "None"])


def filter_by_surface(df: pd.DataFrame, min_surface: float = 30.0) -> pd.DataFrame:
    """Keep only apartments with surface area above the given threshold (in m²)."""
    return df[df["surface_reelle_bati"] >= min_surface].copy()
