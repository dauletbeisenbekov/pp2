import csv, json, os
from connect import get_db

def import_from_csv(filename="contacts.csv"):
    if not os.path.exists(filename): return print("File not found")
    with open(filename, "r", encoding='utf-8') as f:
        reader = csv.DictReader(f)
        with get_db() as conn:
            with conn.cursor() as cur:
                for row in reader:
                    cur.execute("INSERT INTO contacts (first_name, email, birthday) VALUES (%s, %s, %s) RETURNING id",
                                (row['name'], row['email'], row['birthday']))
                    c_id = cur.fetchone()[0]
                    cur.execute("CALL move_to_group(%s, %s)", (row['name'], row['group']))
                    cur.execute("INSERT INTO phones (contact_id, phone, type) VALUES (%s, %s, %s)",
                                (c_id, row['phone'], row['type']))
            conn.commit()
    print("CSV Imported")

def export_to_json():
    query = """
        SELECT c.first_name, c.email, c.birthday, g.name, array_agg(p.phone || ' (' || p.type || ')')
        FROM contacts c
        LEFT JOIN groups g ON c.group_id = g.id
        LEFT JOIN phones p ON c.id = p.contact_id
        GROUP BY c.id, g.name
    """
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(query)
            data = [{"name": r[0], "email": r[1], "birthday": str(r[2]), "group": r[3], "phones": r[4]} for r in cur.fetchall()]
            
            with open("final_export.json", "w", encoding='utf-8') as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
    print("All data exported to final_export.json")

def import_from_json():

    filename = "contacts_export.json"
    if not os.path.exists(filename): return print(f"{filename} not found")
    with open(filename, "r", encoding='utf-8') as f:
        data = json.load(f)
    with get_db() as conn:
        with conn.cursor() as cur:
            for item in data:
                cur.execute("SELECT id FROM contacts WHERE first_name = %s", (item['name'],))
                if cur.fetchone():
                    act = input(f"{item['name']} exists. Skip or Overwrite? (s/o): ")
                    if act == 's': continue
                    cur.execute("DELETE FROM contacts WHERE first_name = %s", (item['name'],))
                cur.execute("INSERT INTO contacts (first_name, email, birthday) VALUES (%s, %s, %s) RETURNING id",
                            (item['name'], item['email'], item['birthday']))
                c_id = cur.fetchone()[0]
                cur.execute("CALL move_to_group(%s, %s)", (item['name'], item['group']))
                for p in item['phones']:
                    parts = p.split(' (')
                    p_val = parts[0]
                    p_type = parts[1].replace(')', '') if len(parts) > 1 else 'mobile'
                    cur.execute("INSERT INTO phones (contact_id, phone, type) VALUES (%s, %s, %s)", (c_id, p_val, p_type))
        conn.commit()
    print("JSON Imported successfully")

def advanced_search():
    q = input("Search: ")
    sort = input("Sort (first_name/email/id): ").strip() or "first_name"
    if sort not in ["first_name", "email", "id"]: sort = "first_name"
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT * FROM search_contacts(%s) ORDER BY {sort}", (q,))
            rows = cur.fetchall()
            if not rows: print("Nothing found")
            for r in rows: print(f"{r[0]} | {r[1]} | {r[2]} | {r[3]}")

def filter_by_group():
    grp = input("Group: ")
    print("1.Name (n) 2.Birth (b) 3.New (i)")
    choice = input("> ").lower()
    sort_map = {"1": "c.first_name", "n": "c.first_name", 
                "2": "c.birthday", "b": "c.birthday", 
                "3": "c.id DESC", "i": "c.id DESC"}
    s = sort_map.get(choice, "c.first_name")
    with get_db() as conn:
        with conn.cursor() as cur:
            cur.execute(f"""
                SELECT c.first_name, c.email, c.birthday, g.name 
                FROM contacts c JOIN groups g ON c.group_id = g.id 
                WHERE g.name ILIKE %s ORDER BY {s}""", (grp,))
            for r in cur.fetchall(): print(f"{r[0]} | {r[1]} | {r[2]} | {r[3]}")

def interactive_pages():
    limit, offset = 5, 0
    while True:
        with get_db() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT * FROM get_paginated_contacts(%s, %s)", (limit, offset))
                rows = cur.fetchall()
                for r in rows: print(f"ID: {r[0]} | {r[1]} | Phones: {r[2]}")
        cmd = input("[n/p/q]: ")
        if cmd == 'n': offset += limit
        elif cmd == 'p': offset = max(0, offset - limit)
        elif cmd == 'q': break

def main():
    menu = {"1": advanced_search, "2": filter_by_group, "3": interactive_pages, 
            "4": export_to_json, "5": import_from_json, "6": lambda: import_from_csv(), "7": exit}
    while True:
        print("\n1.Search 2.Group 3.Pages 4.Export JSON 5.Import JSON 6.Import CSV 7.Exit")
        c = input("> ")
        if c in menu: menu[c]()

if __name__ == "__main__":
    main()