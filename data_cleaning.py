"""Load and validate the SkyCity Auckland Restaurants & Bars workbook.

Run:
    python data_cleaning.py --input "SkyCity_Auckland_Restaurants_Bars_Excel_Project(3).xlsx"

The script writes cleaned_data.csv and data_quality_report.txt to the output folder.
"""
from pathlib import Path
import argparse
import pandas as pd

CHANNEL_ORDER_COLUMNS = [
    "InStoreOrders", "UberEatsOrders", "DoorDashOrders", "SelfDeliveryOrders"
]
NUMERIC_COLUMNS = [
    "AOV", "MonthlyOrders", *CHANNEL_ORDER_COLUMNS,
    "InStoreRevenue", "UberEatsRevenue", "DoorDashRevenue",
    "SelfDeliveryRevenue", "COGSRate", "OPEXRate", "CommissionRate",
    "DeliveryRadiusKM", "DeliveryCostPerOrder", "SD_DeliveryTotalCost",
    "InStoreNetProfit", "UberEatsNetProfit", "DoorDashNetProfit",
    "SelfDeliveryNetProfit", "Total Revenue", "Total Orders",
    "Delivery Orders", "Total Net Profit", "Profit Margin",
]

def load_dataset(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    # Calculated_Data is the sheet used by the supplied Streamlit dashboard.
    book = pd.ExcelFile(path)
    sheet = "Calculated_Data" if "Calculated_Data" in book.sheet_names else book.sheet_names[0]
    return pd.read_excel(path, sheet_name=sheet)

def clean_dataset(df: pd.DataFrame):
    cleaned = df.copy()
    cleaned.columns = [str(c).strip() for c in cleaned.columns]

    for col in NUMERIC_COLUMNS:
        if col in cleaned.columns:
            cleaned[col] = pd.to_numeric(cleaned[col], errors="coerce")

    # Remove exact duplicate records; retain rows with missing values for review.
    duplicate_count = int(cleaned.duplicated().sum())
    cleaned = cleaned.drop_duplicates().copy()

    # Normalize text fields without changing the underlying category meaning.
    for col in ["CuisineType", "RestaurantName", "Segment", "Subregion"]:
        if col in cleaned.columns:
            cleaned[col] = cleaned[col].astype("string").str.strip()

    # Negative order counts are not meaningful; flag them rather than silently
    # converting them to zero.
    negative_order_counts = {}
    for col in CHANNEL_ORDER_COLUMNS:
        if col in cleaned.columns:
            mask = cleaned[col] < 0
            negative_order_counts[col] = int(mask.sum())
            cleaned.loc[mask, col] = pd.NA

    quality = {
        "Rows before duplicate removal": len(df),
        "Rows after duplicate removal": len(cleaned),
        "Exact duplicate rows removed": duplicate_count,
        "Missing cells after cleaning": int(cleaned.isna().sum().sum()),
        "Columns": len(cleaned.columns),
        "Missing values by column": cleaned.isna().sum().to_dict(),
        "Negative order values flagged by column": negative_order_counts,
    }
    return cleaned, quality

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="SkyCity_Auckland_Restaurants_Bars_Excel_Project(3).xlsx")
    parser.add_argument("--output", default="outputs")
    args = parser.parse_args()

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    original = load_dataset(Path(args.input))
    cleaned, quality = clean_dataset(original)
    cleaned.to_csv(output / "cleaned_data.csv", index=False)

    lines = [
        "SKYCITY DATA QUALITY REPORT",
        f"Rows before duplicate removal: {quality['Rows before duplicate removal']}",
        f"Rows after duplicate removal: {quality['Rows after duplicate removal']}",
        f"Exact duplicate rows removed: {quality['Exact duplicate rows removed']}",
        f"Columns: {quality['Columns']}",
        f"Missing cells after cleaning: {quality['Missing cells after cleaning']}",
        "",
        "Missing values by column:",
    ]
    lines += [f"  {k}: {v}" for k, v in quality["Missing values by column"].items()]
    lines += ["", "Negative order values flagged:"]
    lines += [f"  {k}: {v}" for k, v in quality["Negative order values flagged by column"].items()]
    (output / "data_quality_report.txt").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines[:7]))
    print(f"\nSaved cleaned data and report in: {output.resolve()}")

if __name__ == "__main__":
    main()
