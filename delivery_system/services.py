"""
Бизнес-логика: операции с клиентами, курьерами и заказами.
"""
from __future__ import annotations

from typing import List, Optional

from database import get_connection
from models import Client, Courier, Order


ALLOWED_STATUSES = ("создан", "в пути", "доставлен", "отменён")


# -------- Clients --------
def add_client(name: str, phone: str, address: str) -> int:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO clients (name, phone, address) VALUES (%s, %s, %s);",
            (name.strip(), phone.strip(), address.strip()),
        )
        return int(cur.lastrowid)


def list_clients() -> List[Client]:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, name, phone, address FROM clients ORDER BY id;")
        rows = cur.fetchall()
        return [Client(id=r["id"], name=r["name"], phone=r["phone"], address=r["address"]) for r in rows]


def get_client(client_id: int) -> Optional[Client]:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, name, phone, address FROM clients WHERE id = %s;", (client_id,))
        r = cur.fetchone()
        if not r:
            return None
        return Client(id=r["id"], name=r["name"], phone=r["phone"], address=r["address"])


def delete_client(client_id: int) -> None:
    """Удалить клиента. Запрещено, если есть заказы этого клиента."""
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS cnt FROM orders WHERE client_id = %s;", (client_id,))
        row = cur.fetchone()
        if row and int(row["cnt"]) > 0:
            raise ValueError("Нельзя удалить клиента: есть связанные заказы. Сначала удалите заказы клиента.")
        cur.execute("DELETE FROM clients WHERE id = %s;", (client_id,))
        if cur.rowcount == 0:
            raise ValueError("Клиент с таким ID не найден.")


# -------- Couriers --------
def add_courier(name: str, phone: str) -> int:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("INSERT INTO couriers (name, phone) VALUES (%s, %s);", (name.strip(), phone.strip()))
        return int(cur.lastrowid)


def list_couriers() -> List[Courier]:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, name, phone FROM couriers ORDER BY id;")
        rows = cur.fetchall()
        return [Courier(id=r["id"], name=r["name"], phone=r["phone"]) for r in rows]


def get_courier(courier_id: int) -> Optional[Courier]:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, name, phone FROM couriers WHERE id = %s;", (courier_id,))
        r = cur.fetchone()
        if not r:
            return None
        return Courier(id=r["id"], name=r["name"], phone=r["phone"])


def delete_courier(courier_id: int) -> None:
    """Удалить курьера. В заказах courier_id станет NULL (ON DELETE SET NULL)."""
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM couriers WHERE id = %s;", (courier_id,))
        if cur.rowcount == 0:
            raise ValueError("Курьер с таким ID не найден.")


# -------- Orders --------
def add_order(client_id: int, description: str, delivery_address: str) -> int:
    client = get_client(client_id)
    if client is None:
        raise ValueError("Клиент с таким ID не найден.")

    if not description.strip():
        raise ValueError("Описание заказа не может быть пустым.")
    if not delivery_address.strip():
        raise ValueError("Адрес доставки не может быть пустым.")

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO orders (client_id, description, delivery_address, status)
            VALUES (%s, %s, %s, 'создан');
            """,
            (client_id, description.strip(), delivery_address.strip()),
        )
        return int(cur.lastrowid)


def list_orders() -> List[Order]:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT
                o.id,
                o.client_id,
                c.name AS client_name,
                o.courier_id,
                co.name AS courier_name,
                o.description,
                o.delivery_address,
                o.status,
                o.created_at
            FROM orders o
            JOIN clients c ON c.id = o.client_id
            LEFT JOIN couriers co ON co.id = o.courier_id
            ORDER BY o.id;
            """
        )
        rows = cur.fetchall()
        return [
            Order(
                id=r["id"],
                client_id=r["client_id"],
                client_name=r["client_name"],
                courier_id=r["courier_id"],
                courier_name=r["courier_name"],
                description=r["description"],
                delivery_address=r["delivery_address"],
                status=r["status"],
                created_at=r["created_at"],
            )
            for r in rows
        ]


def search_orders(query: str) -> List[Order]:
    q = f"%{query.strip()}%"
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT
                o.id,
                o.client_id,
                c.name AS client_name,
                o.courier_id,
                co.name AS courier_name,
                o.description,
                o.delivery_address,
                o.status,
                o.created_at
            FROM orders o
            JOIN clients c ON c.id = o.client_id
            LEFT JOIN couriers co ON co.id = o.courier_id
            WHERE CAST(o.id AS CHAR) LIKE %s OR c.name LIKE %s
            ORDER BY o.id;
            """,
            (q, q),
        )
        rows = cur.fetchall()
        return [
            Order(
                id=r["id"],
                client_id=r["client_id"],
                client_name=r["client_name"],
                courier_id=r["courier_id"],
                courier_name=r["courier_name"],
                description=r["description"],
                delivery_address=r["delivery_address"],
                status=r["status"],
                created_at=r["created_at"],
            )
            for r in rows
        ]


def set_order_status(order_id: int, status: str) -> None:
    if status not in ALLOWED_STATUSES:
        raise ValueError(f"Недопустимый статус. Допустимо: {', '.join(ALLOWED_STATUSES)}")

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE orders SET status = %s WHERE id = %s;", (status, order_id))
        if cur.rowcount == 0:
            raise ValueError("Заказ с таким ID не найден.")


def assign_courier(order_id: int, courier_id: int) -> None:
    courier = get_courier(courier_id)
    if courier is None:
        raise ValueError("Курьер с таким ID не найден.")

    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE orders SET courier_id = %s WHERE id = %s;", (courier_id, order_id))
        if cur.rowcount == 0:
            raise ValueError("Заказ с таким ID не найден.")


def unassign_courier(order_id: int) -> None:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("UPDATE orders SET courier_id = NULL WHERE id = %s;", (order_id,))
        if cur.rowcount == 0:
            raise ValueError("Заказ с таким ID не найден.")


def delete_order(order_id: int) -> None:
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM orders WHERE id = %s;", (order_id,))
        if cur.rowcount == 0:
            raise ValueError("Заказ с таким ID не найден.")
