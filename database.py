import psycopg2

# ---------------- CONNECTION ----------------
def create_connection():
    conn = psycopg2.connect(
        host="localhost",
        database="postgres",
        user="postgres",
        password="vetrisai@0109"
    )
    return conn


# ---------------- INSERT MATCH ----------------
def insert_match(team1, team2, venue):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO matches (team1, team2, venue)
        VALUES (%s, %s, %s)
        RETURNING id
    """, (team1, team2, venue))

    match_id = cursor.fetchone()[0]

    conn.commit()
    cursor.close()
    conn.close()

    return match_id


# ---------------- INSERT BRAND DATA ----------------
def insert_data(brand, start_time, end_time, duration, placement="unknown", match_id=None, chunk_path=None):
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO brand_visibility 
        (brand, start_time, end_time, duration, placement, match_id, chunk_path)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (brand, start_time, end_time, duration, placement, match_id, chunk_path))

    conn.commit()
    cursor.close()
    conn.close()


# ---------------- FETCH DATA ----------------
def fetch_all_data():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT brand, start_time, end_time, duration, placement 
        FROM brand_visibility
    """)

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return rows


# ---------------- CLEAR TABLE ----------------
def clear_table():
    conn = create_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM brand_visibility;")

    conn.commit()
    cursor.close()
    conn.close()