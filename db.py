import psycopg
import os
from dotenv import load_dotenv

load_dotenv()
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = int(os.getenv("DB_PORT"))

def connect_db():
    conn = psycopg.connect(
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
        host=DB_HOST,
        port=DB_PORT
    )
    return conn

# print("Database connected successfully!")

def insert_health_check(url, status_code, health, response_time, error):
    conn = None
    cur = None
    try:
        conn = connect_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO health_checks(url, status_code, health, response_time, checked_at, error) VALUES(%s, %s, %s, %s, NOW(), %s)", (url, status_code, health, response_time, error))
        conn.commit()
        print("Record inserted successfully!")
    except Exception as e:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def insert_multiple_health_checks(records):
    conn = None
    cur = None
    try:
        conn = connect_db()
        cur = conn.cursor()
        for record in records:
            cur.execute(
                """
                INSERT INTO health_checks
                (url, status_code, health, response_time, checked_at, error)
                VALUES (%s, %s, %s, %s, NOW(), %s)
                """,
                (
                    record["url"],
                    record["status_code"],
                    record["health"],
                    record["response_time"],
                    record["error"]
                )
            )
        conn.commit()

        print("All records inserted successfully!")
        return True
    except Exception as e:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()

def get_health_checks(page, limit, health=None, url=None, sort_by="id",sort_order="ASC"):
    offset=(page-1)*limit
    conn = None
    cur = None
    allowed_columns = ["id", "response_time", "checked_at"]
    allowed_orders = ["ASC", "DESC"]
    if sort_by not in allowed_columns:
        print("Invalid sorting column!")
        return []
    if sort_order not in allowed_orders:
        print("Invalid sorting order!")
        return []
    try:
        conn = connect_db()
        cur = conn.cursor()
        if health and url:
            cur.execute(f"SELECT * FROM health_checks WHERE health=%s AND url ILIKE %s ORDER BY {sort_by} {sort_order} LIMIT %s OFFSET %s", (health, f"%{url}%", limit, offset))
        elif health:
            cur.execute(f"SELECT * FROM health_checks WHERE health=%s ORDER BY {sort_by} {sort_order} LIMIT %s OFFSET %s", (health, limit, offset))
        elif url:
            cur.execute(f"SELECT * FROM health_checks WHERE url ILIKE %s ORDER BY {sort_by} {sort_order} LIMIT %s OFFSET %s", (f"%{url}%", limit, offset))
        
        else:
            cur.execute(f"SELECT * FROM health_checks ORDER BY {sort_by} {sort_order} LIMIT %s OFFSET %s", (limit, offset))
        records=cur.fetchall()
        # records=cur.fetchmany(limit)
        print(records)
        return records
    except Exception as e:
        raise
    finally:
        if cur is not None:
            cur.close()

        if conn is not None:
            conn.close()


def update_health_check(id, response_time):
    conn = None
    cur = None
    try: 
        conn=connect_db()
        cur=conn.cursor()
        cur.execute("UPDATE health_checks SET response_time = %s WHERE id=%s", (response_time, id))
        conn.commit()
        if cur.rowcount > 0:
            return True
        else:
            return False
    except Exception as e:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def get_health_summary():
    conn=None
    cur=None
    try:
        conn=connect_db()
        cur=conn.cursor()
        cur.execute("SELECT COUNT(*) FROM health_checks")
        total_records=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM health_checks WHERE health='Healthy'")
        healthy_records=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM health_checks WHERE health='Unhealthy'")
        unhealthy_records=cur.fetchone()[0]
        cur.execute("SELECT AVG(response_time) FROM health_checks")
        average_response_time=cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FILTER (WHERE health='Healthy') * 100.0 / NULLIF(COUNT(*), 0) FROM health_checks")
        healthy_percentage=cur.fetchone()[0]
        return{
            "total": total_records,
            "healthy": healthy_records,
            "unhealthy": unhealthy_records,
            "health_percentage": round(healthy_percentage, 2) if healthy_percentage is not None else 0,
            "average_response_time": round(average_response_time, 2) if average_response_time is not None else None
        }
    except Exception as e:
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()


def delete_health_check(id):
    conn = None
    cur = None
    try:
        conn=connect_db()
        cur=conn.cursor()
        cur.execute("DELETE FROM health_checks WHERE id=%s", (id,))
        conn.commit()
        if cur.rowcount > 0:
            return True
        else:
            return False
    except Exception as e:
        if conn is not None:
            conn.rollback()
        raise
    finally:
        if cur is not None:
            cur.close()
        if conn is not None:
            conn.close()

# insert_health_check('https://linkin.com', 200, 'Healthy', 0.75, None)
# insert_health_check(
#     "https://test-success.com",
#     200,
#     "Healthy",
#     0.45,
#     None
# )

if __name__ == "__main__":
    insert_health_check(
        "https://test-failure.com",
        500,
        "Unhealthy",
        2.5,
        "Internal Server Error"
    )
    update_health_check(1, 1.75)
    update_health_check(3, 1.75)
    get_health_checks(
        page=1,
        limit=5,
        health="Healthy",
        sort_by="response_time",
        sort_order="DESC"
    )
    delete_health_check(1)

    pass

# cur.execute("INSERT INTO health_checks(url, status_code, health, response_time, checked_at, error) VALUES(%s, %s, %s, %s, NOW(), %s)", ('https://openai.com', 200, 'Healthy', 0.75, None))

# cur.execute("UPDATE health_checks SET response_time = %s WHERE id = %s", (1.25, 7))
# cur.execute("DELETE FROM health_checks WHERE id = %s", (7,))

# try:
#     cur.execute("SELECT invalid_column FROM health_checks")
#     # conn.commit()
#     print("Record fetched successfully!")
# except Exception as e:
#     conn.rollback()
#     print("Error occured:", e)

# # conn.commit()
# # print("Record inserted successfully!")
# # print("Record deleted successfully!")




# records=cur.fetchall()
# # records=cur.fetchone()
# # records=cur.fetchmany(2)

# print(cur.rowcount)
# print(records)

# cur.close()

# conn.close()
