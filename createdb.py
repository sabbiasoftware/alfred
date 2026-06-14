import os
import sys
import sqlite3


def open_db(db_path):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    return conn, cursor


def close_db(conn):
    conn.commit()
    conn.close()


def main():
    db_path = "orders.db"

    if os.path.exists(db_path):
        print(f"Database '{db_path}' already exists.")
        sys.exit(1)

    conn, cursor = open_db(db_path)

    cursor.execute("CREATE TABLE Customer (Id INTEGER, Name TEXT)")
    cursor.execute(
        "CREATE TABLE Item (Id INTEGER, Name TEXT, Price REAL, IsOnSale INTEGER)"
    )
    cursor.execute(
        "CREATE TABLE [Order] (Id INTEGER, CreatedAt TEXT, CustomerId INTEGER, Status INTEGER)"
    )
    cursor.execute(
        "CREATE TABLE OrderItem (OrderId INTEGER, ItemId INTEGER, Quantity INTEGER)"
    )

    cursor.execute("INSERT INTO Customer (Id, Name) VALUES (1, 'Bruce')")
    cursor.execute("INSERT INTO Customer (Id, Name) VALUES (2, 'Robin')")

    items = [
        (1, "Big Mac", 7.99, 0),
        (2, "Quarter Pounder with Cheese", 7.99, 0),
        (3, "Double Quarter Pounder with Cheese Deluxe", 9.89, 0),
        (4, "Cheeseburger", 3.29, 1),
        (5, "Triple Cheeseburger", 6.59, 0),
        (6, "McCrispy", 7.79, 1),
        (7, "Deluxe McCrispy", 8.49, 0),
        (8, "Spicy McCrispy", 7.99, 0),
        (9, "Deluxe Spicy McCrispy", 8.79, 0),
        (10, "Filet-O-Fish", 7.39, 0),
        (11, "Double Filet-O-Fish", 8.29, 0),
        (12, "Hamburger Happy Meal", 6.79, 0),
        (13, "4-pc McNugget Happy Meal", 7.19, 0),
        (14, "6-pc McNugget Happy Meal", 7.89, 0),
        (15, "Apple Pie", 3.01, 1),
        (16, "Blueberry & Crème Pie", 3.01, 0),
        (17, "Mocha", 4.69, 0),
        (18, "Iced Mocha", 5.19, 0),
        (19, "Sugar Free Vanilla Cappuccino", 5.49, 0),
        (20, "Cappuccino", 5.49, 0),
        (21, "Caramel Cappuccino", 5.49, 0),
        (22, "Decaf Coffee", 2.99, 0),
        (23, "Caramel Macchiato", 5.09, 0),
        (24, "Caramel Latte", 5.19, 0),
        (25, "Sugar Free French Vanilla Latte", 5.19, 0),
        (26, "French Fries", 5.49, 1),
        (27, "Coke\u00ae", 2.59, 0),
        (28, "Minute Maid\u00ae Orange Juice", 4.19, 0),
        (29, "Diet Coke\u00ae", 2.59, 0),
        (30, "Hi-C\u00ae Orange", 2.59, 0),
        (31, "Strawberry Banana Smoothie", 5.39, 1),
        (32, "Sweet Iced Tea", 2.59, 0),
        (33, "Mango Pineapple Smoothie", 5.39, 0),
        (34, "Dr Pepper\u00ae", 2.59, 0),
        (35, "DASANI\u00ae Bottled Water", 3.25, 0),
        (36, "Chocolate Milk", 1.99, 0),
        (37, "Frozen Fanta\u00ae Blue Raspberry", 3.69, 0),
        (38, "Frozen Fanta\u00ae Wild Cherry", 3.69, 0),
        (39, "Fanta\u00ae Orange", 2.59, 0),
        (40, "Milk", 1.99, 0),
        (41, "Honest Kids\u00ae Organic Apple Juice Drink", 1.99, 0),
        (42, "Sweet Tea Lemonade", 2.99, 0),
        (43, "Frozen Coca-Cola\u00ae", 3.69, 0),
        (44, "Hot Tea", 1.79, 0),
        (45, "Unsweetened Iced Tea", 2.59, 0),
        (46, "Lemonade", 3.19, 0),
        (47, "Unsweetened Tea Lemonade", 2.99, 0),
        (48, "Coca-Cola\u00ae Zero Sugar", 2.59, 0),
    ]
    cursor.executemany(
        "INSERT INTO Item (Id, Name, Price, IsOnSale) VALUES (?, ?, ?, ?)", items
    )

    close_db(conn)
    print(f"Database '{db_path}' created successfully.")


if __name__ == "__main__":
    main()
