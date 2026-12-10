"""Calculate channel KPIs and export analysis tables/charts.

Run:
    python data_analysis.py --input "SkyCity_Auckland_Restaurants_Bars_Excel_Project(3).xlsx"

Definitions:
- Channel Order Share = channel orders / sum of all four channel orders.
- Aggregator Dependence = (Uber Eats + DoorDash orders) / all channel orders.
- In-Store Reliance = in-store orders / all channel orders.
- Diversification Score = 1 - sum(channel share squared); ranges from 0 to 0.75
  for four equally weighted channels (higher means a more balanced mix).
- Subregion Dominance = channel with the highest order count within each subregion.
"""
from pathlib import Path
import argparse
import pandas as pd
import matplotlib.pyplot as plt

CHANNELS = {
    "In-Store": "InStoreOrders",
    "Uber Eats": "UberEatsOrders",
    "DoorDash": "DoorDashOrders",
    "Self Delivery": "SelfDeliveryOrders",
}

def prepare(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    book = pd.ExcelFile(path)
    sheet = "Calculated_Data" if "Calculated_Data" in book.sheet_names else book.sheet_names[0]
    df = pd.read_excel(path, sheet_name=sheet)
    required = list(CHANNELS.values())
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Required order columns are missing: {missing}")
    for col in required:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0).clip(lower=0)
    df["Total_Channel_Orders"] = df[required].sum(axis=1)
    return df

def calculate_kpis(df: pd.DataFrame):
    totals = df[list(CHANNELS.values())].sum()
    grand_total = float(totals.sum())
    if grand_total == 0:
        raise ValueError("The dataset has zero channel orders; KPI shares cannot be calculated.")
    shares = totals / grand_total
    channel_table = pd.DataFrame({
        "Channel": list(CHANNELS.keys()),
        "Orders": [int(totals[col]) for col in CHANNELS.values()],
        "Order Share (%)": [float(shares[col] * 100) for col in CHANNELS.values()],
    })
    aggregator = float((totals["UberEatsOrders"] + totals["DoorDashOrders"]) / grand_total)
    instore = float(totals["InStoreOrders"] / grand_total)
    diversification = float(1 - (shares ** 2).sum())
    kpi_table = pd.DataFrame([
        ["Total restaurants/records", int(len(df)), "count"],
        ["Total channel orders", int(grand_total), "orders"],
        ["Aggregator Dependence Index", aggregator * 100, "%"],
        ["In-Store Reliance Ratio", instore * 100, "%"],
        ["Channel Diversification Score", diversification, "0 to 0.75"],
    ], columns=["KPI", "Value", "Unit"])
    return channel_table, kpi_table

def grouped_share(df, group_col):
    counts = df.groupby(group_col, dropna=False)[list(CHANNELS.values())].sum()
    denom = counts.sum(axis=1).replace(0, pd.NA)
    shares = counts.div(denom, axis=0).fillna(0) * 100
    shares.columns = list(CHANNELS.keys())
    return counts, shares

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="SkyCity_Auckland_Restaurants_Bars_Excel_Project(3).xlsx")
    parser.add_argument("--output", default="outputs")
    args = parser.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    df = prepare(Path(args.input))
    channel, kpis = calculate_kpis(df)
    channel.to_csv(out / "channel_order_share.csv", index=False)
    kpis.to_csv(out / "kpi_summary.csv", index=False)

    if "Subregion" in df.columns:
        counts, shares = grouped_share(df, "Subregion")
        subregion = counts.copy()
        subregion.columns = [f"{c} Orders" for c in CHANNELS]
        subregion["Dominant Channel"] = counts.rename(columns={v:k for k,v in CHANNELS.items()}).idxmax(axis=1)
        subregion = subregion.join(shares.add_suffix(" Share (%)"))
        subregion.to_csv(out / "subregion_channel_analysis.csv")

        ax = shares.plot(kind="bar", figsize=(10, 6))
        ax.set_title("Channel Order Share by Subregion")
        ax.set_xlabel("Subregion")
        ax.set_ylabel("Order share (%)")
        ax.legend(title="Channel")
        plt.tight_layout()
        plt.savefig(out / "subregion_channel_share.png", dpi=160)
        plt.close()

    if "CuisineType" in df.columns:
        cuisine_counts, cuisine_shares = grouped_share(df, "CuisineType")
        cuisine_counts.to_csv(out / "cuisine_channel_orders.csv")
        cuisine_shares.to_csv(out / "cuisine_channel_shares_percent.csv")
        ax = cuisine_shares.plot(kind="bar", figsize=(12, 6))
        ax.set_title("Channel Order Share by Cuisine")
        ax.set_xlabel("Cuisine")
        ax.set_ylabel("Order share (%)")
        ax.legend(title="Channel")
        plt.tight_layout()
        plt.savefig(out / "cuisine_channel_share.png", dpi=160)
        plt.close()

    ax = channel.set_index("Channel")["Orders"].plot(kind="bar", figsize=(8, 5))
    ax.set_title("Overall Orders by Channel")
    ax.set_xlabel("Channel")
    ax.set_ylabel("Orders")
    plt.tight_layout()
    plt.savefig(out / "overall_channel_orders.png", dpi=160)
    plt.close()

    print("\nCHANNEL ORDER SHARE")
    print(channel.to_string(index=False, formatters={"Order Share (%)": "{:.2f}".format}))
    print("\nKPI SUMMARY")
    print(kpis.to_string(index=False))
    print(f"\nAnalysis files saved in: {out.resolve()}")

if __name__ == "__main__":
    main()
