import streamlit as st
import pandas as pd
import yfinance as yf

st.title("📊 Stock Growth Consistency Analyzer")

# Step 1: Upload Excel file
uploaded_file = st.file_uploader("Upload Excel file", type=["xlsx", "xls"])

if uploaded_file:
    # Step 2: Handle multiple sheets
    xls = pd.ExcelFile(uploaded_file)
    sheet_name = (
        xls.sheet_names[0]
        if len(xls.sheet_names) == 1
        else st.selectbox("Select Sheet", xls.sheet_names)
    )

    df = pd.read_excel(xls, sheet_name=sheet_name)

    required_cols = {"Stock Name", "Symbol", "Date", "Amount"}

    if required_cols.issubset(df.columns):
        results = []

        # Step 3: Process each stock
        for symbol, group in df.groupby("Symbol"):
            group = group.sort_values("Date")
            amounts = group["Amount"].values

            # Count increasing pattern within 10% deviation
            consistent_count = 0
            for i in range(1, len(amounts)):
                if amounts[i] >= amounts[i - 1] * 0.9:
                    consistent_count += 1

            # Total count of appearances
            total_appearances = len(group)

            # Step 4: Filter if consistent >= 4
            if consistent_count >= 4:
                stock_name = group["Stock Name"].iloc[0]

                # Step 5: Fetch market cap from Yahoo Finance (NSE)
                try:
                    ticker = yf.Ticker(f"{symbol}.NS")
                    market_cap = ticker.info.get("marketCap", None)
                except Exception:
                    market_cap = None

                total_amount = group["Amount"].sum()
                ratio = None
                if market_cap and market_cap > 0:
                    ratio = (total_amount * 100 * 10000000) / market_cap

                # Step 6: Only include if ratio > 1
                if ratio and ratio > 1:
                    results.append({
                        "Stock Name": stock_name,
                        "Symbol": symbol,
                        "Total Appearances": total_appearances,
                        "Consistent Growth": consistent_count,
                        "Total Amount": total_amount,
                        "Market Cap": market_cap,
                        "Amount/MarketCap (%)": ratio
                    })

        if results:
            result_df = pd.DataFrame(results)
            st.subheader("Qualified Stocks (Ratio > 1)")
            st.dataframe(result_df)
        else:
            st.warning("No stock met the ratio > 1 condition.")
    else:
        st.error("File must include: Stock Name, Symbol, Date, and Amount")
