#!/usr/bin/env python3
"""
Analyse des prix des appartements à Grenoble à partir des fichiers DVF
dans le dossier data-dvf/.

Workflow:
1. Lire tous les fichiers CSV depuis data-dvf/
2. Filtrer pour ne garder que les appartements
3. Écrire le résultat dans appartment_mutations.csv
4. Lire appartment_mutations.csv
5. Supprimer les outliers (prix/m² > 20 000 €)
6. Écrire le résultat dans appartments_mutations_without_outlier.csv
7. Lire appartments_mutations_without_outliers.csv
8. Supprimer les appartements de plus de 70 m²
9. Générer tous les graphiques individuels (fichiers HTML séparés)
10. Ouvrir le tableau de bord complet dans le navigateur
"""

from pathlib import Path

from mutations_pricing.csv_utils import (
    read_mutations_from_dir,
    filter_appartements,
    write_filtered_csv,
    read_filtered_csv,
    remove_outliers,
    write_cleaned_csv,
    read_cleaned_csv,
)
from mutations_pricing.plots import save_individual_plots
from mutations_pricing.dashboard import create_dashboard, open_in_browser

CSV_DIR = Path("data-dvf")
FILTERED_CSV = Path("appartment_mutations.csv")
CLEANED_CSV = Path("appartments_mutations_without_outlier.csv")
OUTPUT_DIR = Path("plots")
DASHBOARD_HTML = OUTPUT_DIR / "dashboard.html"

PRICE_M2_MAX = 20_000  # outlier threshold in €/m²


def main() -> None:
    # Step 1 & 2: Read raw CSVs from data-dvf/ and filter for apartments
    print("── Step 1 & 2: Reading DVF files from data-dvf/ and filtering for apartments ──")
    df_raw = read_mutations_from_dir(CSV_DIR)
    df_appartements = filter_appartements(df_raw)
    print(f"   → {len(df_appartements)} apartments found")

    # Step 3: Write filtered data
    print("── Step 3: Writing filtered CSV ──")
    write_filtered_csv(df_appartements, FILTERED_CSV)

    # Step 4: Read filtered CSV (with price/m² and address computed)
    print("── Step 4: Reading filtered CSV ──")
    df_filtered = read_filtered_csv(FILTERED_CSV)
    print(f"   → {len(df_filtered)} valid apartment rows after cleaning")

    # Step 5: Remove outliers
    print("── Step 5: Removing outliers ──")
    df_cleaned = remove_outliers(df_filtered, max_price_m2=PRICE_M2_MAX)
    n_removed = len(df_filtered) - len(df_cleaned)
    print(f"   → Removed {n_removed} outliers (price/m² > {PRICE_M2_MAX} €)")

    # Step 6: Write cleaned data
    print("── Step 6: Writing cleaned CSV ──")
    write_cleaned_csv(df_cleaned, CLEANED_CSV)

    # Step 7: Read cleaned CSV
    print("── Step 7: Reading cleaned CSV ──")
    df_cleaned_loaded = read_cleaned_csv(CLEANED_CSV)
    print(f"   → {len(df_cleaned_loaded)} rows loaded")

    # Step 7b: Remove apartments above 70 m²
    print("── Step 7b: Removing apartments above 70 m² ──")
    df_final = df_cleaned_loaded[df_cleaned_loaded["surface_reelle_bati"] < 70.0].copy()
    n_excluded = len(df_cleaned_loaded) - len(df_final)
    print(f"   → Excluded {n_excluded} apartments (surface ≥ 70 m²)")
    print(f"   → {len(df_final)} rows ready for plotting")

    # Step 8: Generate and save individual plots
    print("── Step 8: Generating individual plots ──")
    plot_paths = save_individual_plots(df_final, OUTPUT_DIR)

    # Step 9: Create dashboard and open in browser
    print("── Step 9: Creating dashboard and opening browser ──")
    create_dashboard(OUTPUT_DIR, DASHBOARD_HTML)
    open_in_browser(DASHBOARD_HTML)

    print("\n✅ All done!")


if __name__ == "__main__":
    main()