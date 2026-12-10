# SkyCity Auckland Restaurants & Bars — Python Source Files

## Included files
- `app.py` — interactive Streamlit dashboard.
- `data_cleaning.py` — dataset loading, basic cleaning and data-quality report.
- `data_analysis.py` — channel KPIs, cuisine/subregion analysis and chart exports.
- `requirements.txt` — Python dependencies.
- `SkyCity_Auckland_Restaurants_Bars_Excel_Project(3).xlsx` — supplied workbook.

## Setup in VS Code (Windows)
1. Extract this ZIP file.
2. Open the extracted folder in VS Code.
3. Open Terminal → New Terminal.
4. Create and activate a virtual environment (recommended):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
5. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```

## Run the data cleaning and analysis
```powershell
python data_cleaning.py
python data_analysis.py
```
The scripts create an `outputs` folder containing CSV analysis tables, a data-quality report and PNG charts.

## Run the interactive dashboard
```powershell
python -m streamlit run app.py
```
The Excel workbook should be in the same folder as `app.py`, or it can be uploaded from the dashboard sidebar.

## KPI definitions used
- Channel Order Share (%) = channel orders ÷ total orders across the four listed channels × 100.
- Aggregator Dependence Index (%) = (Uber Eats orders + DoorDash orders) ÷ total channel orders × 100.
- In-Store Reliance Ratio (%) = in-store orders ÷ total channel orders × 100.
- Channel Diversification Score = 1 − sum of squared channel shares (shares expressed as proportions).
- Subregion Channel Dominance = channel with the greatest order count within each subregion.

The diversification score is a concentration-based index. With four channels, it is 0 when all orders are in one channel and reaches 0.75 when orders are equally distributed.

## Important validation note
The workbook has 1,696 rows and contains `Raw_Data`, `Calculated_Data`, `Analysis`, and `Dashboard` sheets. The analysis scripts use the `Calculated_Data` sheet when it is present. The scripts recalculate channel shares from the four order-count columns rather than relying on pre-existing share fields.

Check the generated outputs against the project report before submitting. Keep only results that match the workbook and your final analysis. These source files are a reproducible implementation; they do not replace the need to include your final report, workbook, dashboard evidence and video link if required by your evaluator.
