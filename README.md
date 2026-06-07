# Mutations Pricing

A vibe-coded tool to evaluate property prices in a given area based on official real-estate transaction data from France.

Data comes from [**DVF** (Demandes de Valeurs Foncières)](https://app.dvf.etalab.gouv.fr/), the French government's open dataset of past property sales.

## Usage

1. Download the CSV dataset for the *commune* (town) you are interested in from [https://app.dvf.etalab.gouv.fr/](https://app.dvf.etalab.gouv.fr/).
2. Place the downloaded CSV file(s) inside the `data-dvf/` folder.
3. Run the analysis script:

```bash
python plot_appartements.py
```

The script will generate price-per-m² plots in the `plots/` directory and open an interactive dashboard in your browser.

## Requirements

- Python ≥ 3.10
- Install dependencies with `poetry install`

## Notes

- Only CSV files placed in `data-dvf/` will be processed.
- This is not investment advice – just a quick, data-driven snapshot for curiosity.