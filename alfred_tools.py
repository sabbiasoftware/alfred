import sqlite3
from datetime import datetime
from langchain.tools import tool
from tabulate import tabulate

OS_CART = 1
OS_PLACED = 2


def open_db(db_path) -> tuple[sqlite3.Connection, sqlite3.Cursor]:
    """Opens connection to the orders database.

    Args:
        db_path: Path to the SQLite database file.

    Returns:
        A tuple of (connection, cursor).
    """
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    return conn, cursor


def close_db(conn) -> None:
    """Commits changes and closes the database connection.

    Args:
        conn: The database connection to close.
    """
    conn.commit()
    conn.close()


def get_cart_order_id(customer_id: int) -> int | None:
    """Queries for a CART-status order for the given customer.

    Args:
        customer_id: The ID of the customer.

    Returns:
        The order ID if a cart exists, otherwise None.
    """
    conn, cursor = open_db("orders.db")
    cursor.execute(
        "SELECT Id FROM [Order] WHERE CustomerId = ? AND Status = ?",
        (customer_id, OS_CART),
    )
    row = cursor.fetchone()
    close_db(conn)
    if row is None:
        return None
    return row[0]


@tool
def format_order(items: list[list[str | int | float | bool]]) -> str:
    """Formats raw order data into a nicely formatted tabular string.

    Args:
        items: Iterable of rows to format.

    Returns:
        A string containing the formatted table.
    """
    headers = ["Item Id", "Item Name", "Unit Price", "Qty", "On Sale?"]
    return tabulate(items, headers=headers, tablefmt="rounded_grid")


@tool
def read_customer(customer_id: int) -> dict | None:
    """Reads a customer by ID and returns their details.

    Args:
        customer_id: The ID of the customer.

    Returns:
        A dict with keys "id" and "name" if found, otherwise None.
    """
    conn, cursor = open_db("orders.db")
    cursor.execute("SELECT Id, Name FROM Customer WHERE Id = ?", (customer_id,))
    row = cursor.fetchone()
    close_db(conn)
    if row is None:
        return None
    return {"id": row[0], "name": row[1]}


@tool
def read_items(
    name_filter: str | None = None, is_on_sale_filter: int | None = None
) -> list[tuple[int, str, float, int]]:
    """Reads items with optional filtering by name and/or sale status.

    Args:
        name_filter: Substring to match against item names (case-insensitive).
        is_on_sale_filter: If 1, only items on sale; if 0, only items not on sale.

    Returns:
        A list of tuples of (item id, name, price, is_on_sale).
    """
    conn, cursor = open_db("orders.db")
    query = "SELECT Id, Name, Price, IsOnSale FROM Item"
    params: list = []
    conditions = []

    if name_filter:
        conditions.append("LOWER(Name) LIKE LOWER(?)")
        params.append(f"%{name_filter}%")

    if is_on_sale_filter is not None:
        conditions.append("IsOnSale = ?")
        params.append(is_on_sale_filter)

    if conditions:
        query += " WHERE " + " AND ".join(conditions)

    cursor.execute(query, params)
    rows = cursor.fetchall()
    close_db(conn)
    return rows


@tool
def create_cart(customer_id: int) -> int:
    """Creates a new cart for a customer.

    Args:
        customer_id: The ID of the customer.

    Returns:
        0 on success, 1 if a cart already exists for the customer.
    """
    if get_cart_order_id(customer_id) is not None:
        return 1

    conn, cursor = open_db("orders.db")
    cursor.execute("SELECT COALESCE(MAX(Id), 0) + 1 FROM [Order]")
    next_id = cursor.fetchone()[0]
    cursor.execute(
        "INSERT INTO [Order] (Id, CreatedAt, CustomerId, Status) VALUES (?, ?, ?, ?)",
        (next_id, datetime.now().isoformat(), customer_id, OS_CART),
    )
    close_db(conn)
    return 0


@tool
def delete_cart(customer_id: int) -> int:
    """Deletes a customer's cart and its items.

    Args:
        customer_id: The ID of the customer.

    Returns:
        0 on success, 1 if the cart does not exist.
    """
    cart_order_id = get_cart_order_id(customer_id)
    if cart_order_id is None:
        return 1

    conn, cursor = open_db("orders.db")
    cursor.execute("DELETE FROM OrderItem WHERE OrderId = ?", (cart_order_id,))
    cursor.execute("DELETE FROM [Order] WHERE Id = ?", (cart_order_id,))
    close_db(conn)
    return 0


def _read_order(order_id: int) -> list[tuple[int, str, float, int, int]] | None:
    conn, cursor = open_db("orders.db")

    cursor.execute("SELECT Id FROM [Order] WHERE Id = ?", (order_id,))
    if cursor.fetchone() is None:
        close_db(conn)
        return None

    cursor.execute(
        "SELECT OrderItem.ItemId, Item.Name, Item.Price, OrderItem.Quantity, Item.IsOnSale "
        "FROM OrderItem "
        "JOIN Item ON Item.Id = OrderItem.ItemId "
        "WHERE OrderItem.OrderId = ?",
        (order_id,),
    )
    rows = cursor.fetchall()
    close_db(conn)
    return rows


@tool
def read_order(order_id: int) -> list[tuple[int, str, float, int, int]] | None:
    """Returns the contents of an order.

    Args:
        order_id: The ID of the order.

    Returns:
        A list of tuples of (item id, name, price, quantity, is_on_sale), or None if the order does not exist.
    """
    return _read_order(order_id)


def _read_order_total(order_id: int) -> float | None:
    items = _read_order(order_id)
    if items is None:
        return None
    total = sum(price * quantity for _, _, price, quantity, _ in items)
    return total


@tool
def read_order_total(order_id: int) -> float | None:
    """Calculates the total price of an order.

    Args:
        order_id: The ID of the order.

    Returns:
        The sum of price times quantity for all items, or None if the order does not exist.
    """
    return _read_order_total(order_id)


@tool
def read_cart(customer_id: int) -> list[tuple[int, str, float, int, int]] | None:
    """Returns the contents of a customer's cart.

    Args:
        customer_id: The ID of the customer.

    Returns:
        A list of tuples of (item id, name, price, quantity, is_on_sale), or None if the cart does not exist.
    """
    cart_order_id = get_cart_order_id(customer_id)
    if cart_order_id is None:
        return None
    return _read_order(cart_order_id)


@tool
def read_cart_total(customer_id: int) -> float | None:
    """Calculates the total price of a customer's cart.

    Args:
        customer_id: The ID of the customer.

    Returns:
        The total price of all items in the cart, or None if the cart does not exist.
    """
    cart_order_id = get_cart_order_id(customer_id)
    if cart_order_id is None:
        return None
    return _read_order_total(cart_order_id)


@tool
def search_orders(
    customer_id: int,
    min_created_at: datetime | None = None,
    max_created_at: datetime | None = None,
) -> list[int]:
    """Searches orders by customer ID and optional creation date range.

    Args:
        customer_id: The ID of the customer.
        min_created_at: Minimum creation date (inclusive).
        max_created_at: Maximum creation date (inclusive).

    Returns:
        A list of order IDs matching the criteria.
    """
    conn, cursor = open_db("orders.db")
    query = "SELECT Id FROM [Order] WHERE CustomerId = ?"
    params: list = [customer_id]

    if min_created_at is not None:
        query += " AND CreatedAt >= ?"
        params.append(min_created_at.isoformat())

    if max_created_at is not None:
        query += " AND CreatedAt <= ?"
        params.append(max_created_at.isoformat())

    cursor.execute(query, params)
    rows = cursor.fetchall()
    close_db(conn)
    return [row[0] for row in rows]


@tool
def place_order(customer_id: int) -> int:
    """Places the order for the current cart (changes status from CART to PLACED).

    Args:
        customer_id: The ID of the customer.

    Returns:
        0 on success, 1 if no cart exists.
    """
    cart_order_id = get_cart_order_id(customer_id)
    if cart_order_id is None:
        return 1

    conn, cursor = open_db("orders.db")
    cursor.execute(
        "UPDATE [Order] SET Status = ? WHERE Id = ?",
        (OS_PLACED, cart_order_id),
    )
    close_db(conn)
    return 0


@tool
def update_cart(
    customer_id: int, item_id: int, quantity: int, is_relative: bool
) -> int:
    """Updates the quantity of an item in the customer's cart.

    If is_relative is False, sets the quantity of the item to the given value.
    If is_relative is True, the given quantity is added to the existing quantity.

    Args:
        customer_id: The ID of the customer.
        item_id: The ID of the item.
        quantity: The quantity to set or add. Must be non-negative when is_relative is False.
        is_relative: If True, quantity is relative adjustment; if False, quantity is absolute.

    Returns:
        0 on success, 1 if the cart does not exist, 2 if the resulting quantity would be negative.
    """
    cart_order_id = get_cart_order_id(customer_id)
    if cart_order_id is None:
        return 1

    if not is_relative and quantity < 0:
        return 2

    conn, cursor = open_db("orders.db")

    cursor.execute(
        "SELECT Quantity FROM OrderItem WHERE OrderId = ? AND ItemId = ?",
        (cart_order_id, item_id),
    )
    row = cursor.fetchone()
    item_in_cart = row is not None

    if not is_relative:
        if item_in_cart:
            if quantity == 0:
                cursor.execute(
                    "DELETE FROM OrderItem WHERE OrderId = ? AND ItemId = ?",
                    (cart_order_id, item_id),
                )
            else:
                cursor.execute(
                    "UPDATE OrderItem SET Quantity = ? WHERE OrderId = ? AND ItemId = ?",
                    (quantity, cart_order_id, item_id),
                )
        elif quantity > 0:
            cursor.execute(
                "INSERT INTO OrderItem (OrderId, ItemId, Quantity) VALUES (?, ?, ?)",
                (cart_order_id, item_id, quantity),
            )
    else:
        if item_in_cart:
            current_qty = row[0]
            new_qty = current_qty + quantity
            if new_qty < 0:
                close_db(conn)
                return 2
            elif new_qty == 0:
                cursor.execute(
                    "DELETE FROM OrderItem WHERE OrderId = ? AND ItemId = ?",
                    (cart_order_id, item_id),
                )
            else:
                cursor.execute(
                    "UPDATE OrderItem SET Quantity = ? WHERE OrderId = ? AND ItemId = ?",
                    (new_qty, cart_order_id, item_id),
                )
        else:
            cursor.execute(
                "INSERT INTO OrderItem (OrderId, ItemId, Quantity) VALUES (?, ?, ?)",
                (cart_order_id, item_id, quantity),
            )

    close_db(conn)
    return 0
