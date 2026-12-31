import sqlite3
from datetime import date, timedelta 

with sqlite3.connect("database.db") as conn:

    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id TEXT PRIMARY KEY,
            item TEXT,
            amount REAL,
            status TEXT,
            delivered_on TEXT,
            refunded INTEGER,
            refunded_on TEXT,
            partial_refund INTEGER,
            disputed INTEGER)""")
    
    names = ["Suraj", "Diya", "Vivaan", "Ananya", "Aditya", "Isha", "Arjun", "Meera", "Kabir", "Sara",
             "Rehan", "Priya", "Rishu", "Siddharth", "Vihaan", "Riya", "Karan", "Pooja", "Dev", "Musaif"]
    # item, amount (Rs), days since delivery, refunded, partial_refund, disputed
    orders = [
        ("Phone cover", 299, 2, 0, 0, 0), ("Headphones", 2499, 3, 0, 0, 0),
        ("T-shirt", 599, 12, 0, 0, 0), ("Water bottle", 449, 1, 1, 0, 0),
        ("Keyboard", 899, 5, 0, 0, 0), ("Smartwatch", 4999, 4, 0, 0, 0),
        ("Notebook set", 199, 6, 0, 0, 0), ("Shoes", 1899, 9, 0, 0, 0),
        ("Mouse", 549, 3, 0, 1, 0), ("Backpack", 999, 7, 0, 0, 0),
        ("Desk lamp", 749, 2, 0, 0, 1), ("Monitor", 9999, 1, 0, 0, 0),
        ("USB cable", 149, 20, 0, 0, 0), ("Speaker", 1299, 6, 0, 0, 0),
        ("Book", 350, 4, 0, 0, 0), ("Trimmer", 1000, 2, 0, 0, 0),
        ("Charger", 699, 8, 0, 0, 0), ("Jacket", 2199, 15, 0, 0, 0),
        ("Power bank", 999, 0, 0, 0, 0), ("Sunglasses", 799, 5, 1, 0, 0),
    ]

    for name , order in zip(names, orders):
        item , amount, days, refunded, partial, disputed = order 
        delivered_on = date.today() - timedelta(days=days)

        conn.execute("""INSERT OR IGNORE INTO orders VALUES (?,?,?,?,?,?,?,?,?)""",
                     (name,item,amount,"paid",delivered_on.isoformat(),
                      refunded, date.today().isoformat() if refunded else None,
                      partial,disputed))


    


# def welcome():
#     name = input("give the name: ")
#     pas = input("give the password: ")

#     with sqlite3.connect("database.db") as conn:
#         cursor = conn.cursor() 
#         result = cursor.execute("""
#                                     SELECT name, pass from users WHERE name = ? and pass = ?)""",
#                                     (name,pas))
#         if result:
#             return "Welcome to the portal"
#         return None 



