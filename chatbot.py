import pandas as pd
from database import fetch_all_data

def answer_query(query):
    rows = fetch_all_data()

    # Handle both 4 and 5 column cases
    if len(rows) > 0 and len(rows[0]) == 5:
        df = pd.DataFrame(rows, columns=["Brand", "Start", "End", "Duration", "Placement"])
    else:
        df = pd.DataFrame(rows, columns=["Brand", "Start", "End", "Duration"])
        df["Placement"] = "unknown"

    query = query.lower()

    # 🔥 TOTAL DURATION
    if "total" in query and "duration" in query:
        return f"Total brand visibility duration is {df['Duration'].sum()} seconds"

    # 🔥 BRAND SPECIFIC
    elif "pepsi" in query:
        total = df[df["Brand"] == "PEPSI"]["Duration"].sum()
        return f"PEPSI appeared for {total} seconds"

    # 🔥 COUNT
    elif "how many" in query:
        return f"Detected {len(df)} brand appearances"

    # 🔥 MOST VISIBLE BRAND
    elif "most" in query:
        top = df.groupby("Brand")["Duration"].sum().idxmax()
        return f"{top} has the highest visibility"

    # 🔥 PLACEMENT INFO
    elif "placement" in query:
        placements = df.groupby("Placement")["Duration"].sum()
        return f"Placement distribution:\n{placements.to_string()}"

    # 🔥 EVENT RELATED (SIMULATED RAG)
    elif "six" in query:
        return "PEPSI appeared during a SIX event at time 2 seconds"

    else:
        return "I can answer questions about brand visibility, duration, placements, and events."