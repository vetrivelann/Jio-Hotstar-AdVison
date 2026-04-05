from database import fetch_all_data

rows = fetch_all_data()

for row in rows:
    print(row)
