
import requests
import pandas as pd
from pathlib import Path

# Project folders
PROJECT_FOLDER = Path(__file__).parent
RAW_FOLDER = PROJECT_FOLDER / "data" / "raw"

# Create raw folder if it doesn't exist
RAW_FOLDER.mkdir(parents=True, exist_ok=True)

# Mutual fund schemes and their AMFI codes
schemes = {
    "HDFC_Top_100": 125497,
    "SBI_Bluechip": 119551,
    "ICICI_Bluechip": 120503,
    "Nippon_Large_Cap": 118632,
    "Axis_Bluechip": 119092,
    "Kotak_Bluechip": 120841
}

print("=" * 60)
print("LIVE MUTUAL FUND NAV DATA FETCH")
print("=" * 60)

for scheme_name, scheme_code in schemes.items():

    url = f"https://api.mfapi.in/mf/{scheme_code}"

    print(f"\nFetching: {scheme_name}")

    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()

        result = response.json()

        # Extract NAV records
        nav_data = result.get("data", [])

        if not nav_data:
            print("No NAV data available.")
            continue

        df = pd.DataFrame(nav_data)

        # Convert NAV to numeric
        df["nav"] = pd.to_numeric(df["nav"], errors="coerce")

        # Add scheme information
        df["scheme_code"] = scheme_code
        df["scheme_name"] = scheme_name

        # Save CSV file
        output_file = RAW_FOLDER / f"{scheme_name}_live_nav.csv"

        df.to_csv(output_file, index=False)

        print("Successfully fetched NAV data!")
        print("Records:", len(df))
        print("Saved to:", output_file)

    except requests.exceptions.RequestException as e:
        print("API connection error:", e)

    except Exception as e:
        print("Error:", e)

print("\n" + "=" * 60)
print("LIVE NAV FETCH COMPLETED!")
print("=" * 60)
