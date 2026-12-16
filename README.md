# InspectIQ - NYC Restaurant Health Compliance Tool

## Project Overview
A data-driven business application that helps NYC restaurant owners identify common health code violation risks and receive actionable recommendations based on official DOHMH inspection data.

## Files Included
- `app.py` - Streamlit application (Dashboard + Functional Pilot)
- `requirements.txt` - Python dependencies
- Aggregated CSV files used by the app:
  - `grade_by_boro.csv`
  - `top_critical_violations.csv`
  - `top_violations_by_cuisine.csv`
  - `top_violations_by_boro_cuisine.csv`
  - `overall_stats.csv`
- `data_cleaning_script.py` - Script used to clean and aggregate the original dataset
- Final report (DOCX)

## How to Run the Application
1. Ensure Python 3.8+ is installed.
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Place all CSV files in the same directory as `app.py`.
4. Run:
   ```
   streamlit run app.py
   ```
5. Open the provided local URL in your browser.

## Data Source
Original dataset: [DOHMH New York City Restaurant Inspection Results](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j)

Downloaded via: https://data.cityofnewyork.us/api/views/43nn-pn8j/rows.csv?accessType=DOWNLOAD

## Notes
- The app uses pre-aggregated statistics derived from inspections dated 2020 and later for performance and relevance.
- Full cleaning and aggregation logic is documented in `data_cleaning_script.py`.
- This is a functional pilot for educational purposes.
