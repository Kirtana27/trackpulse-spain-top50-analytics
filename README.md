# TRACKPULSE — Spain Top 50 Intelligence
Unified Mentor internship | Kirtana Kalambe

## Run locally
Place the unchanged Atlantic_Spain.csv in data/raw. Run `python validate.py`, then `python -m streamlit run app.py`. Run `python run_sql.py` for SQL analysis. The processed CSV is generated locally; only publish it if authorized. Cloud deployment uses the processed CSV if the raw file is absent.

## Methodology
Track identity is normalized title + artist, not a platform ID. Last row per date/rank resolves the conflicting snapshot; first-row sensitivity is printed by validation. Missing dates are not exits. Observed days count chart appearances, not release age. Lifecycle stages use within-spell rank changes and a seven-observation new-entry window. Mature is a residual classification. Filtered metrics describe selected observations, not complete lifetimes. Rotation uses full chart dates and excludes nonconsecutive pairs. Survival analysis is exploratory, excludes initial left-censored spells and spells ending before missing dates, and right-censors final spells. Missing dates can still affect observed spell duration. No causal or release-age claims.

## KPIs
Mean observed days; mean calendar days to first best rank; mean exits / 50; mean overlap / 50; explicit-to-clean mean days ratio; single-to-album mean days ratio. The last two and stability are analyst-defined operational measures.
