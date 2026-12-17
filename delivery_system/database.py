"""
Модуль работы с базой данных MySQL.
Система учёта доставки заказов.
"""
from __future__ import annotations

from contextlib import contextmanager
from typing import Generator

import pymysql
from pymysql.cursors import DictCursor


# Настройки подключения (при необходимости измените под свою среду)
DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "",
    "database": "delivery_db",
    "charset": "utf8mb4",
    "autocommit": False,
}


@contextmanager
def get_connection() -> Generator[pymysql.connections.Connection, None, None]:
    conn = pymysql.connect(cursorclass=DictCursor, **DB_CONFIG)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """Создание базы/таблиц (БД должна существовать или её нужно создать заранее)."""
    with get_connection() as conn:
        cur = conn.cursor()

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS clients (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                phone VARCHAR(100) NOT NULL,
                address VARCHAR(500) NOT NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS couriers (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                phone VARCHAR(100) NOT NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INT AUTO_INCREMENT PRIMARY KEY,
                client_id INT NOT NULL,
                courier_id INT NULL,
                description VARCHAR(1000) NOT NULL,
                delivery_address VARCHAR(500) NOT NULL,
                status VARCHAR(50) NOT NULL DEFAULT 'создан',
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE RESTRICT,
                FOREIGN KEY (courier_id) REFERENCES couriers(id) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
            """
        )


def seed_demo_data() -> None:
    """Добавить демо-данные, если таблица clients пуста."""
    with get_connection() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS cnt FROM clients;")
        row = cur.fetchone()
        if row and int(row["cnt"]) > 0:
            return

        cur.execute(
            "INSERT INTO clients (name, phone, address) VALUES (%s, %s, %s), (%s, %s, %s), (%s, %s, %s);",
            (
                "Иван Петров", "+7 900 111-22-33", "г. Тверь, ул. Ленина, 10",
                "Мария Сидорова", "+7 900 222-33-44", "г. Тверь, пр-т Калинина, 5",
                'ООО "Ромашка"', "+7 4822 55-66-77", "г. Тверь, ул. Советская, 1",
            ),
        )
        cur.execute(
            "INSERT INTO couriers (name, phone) VALUES (%s, %s), (%s, %s);",
            ("Алексей Курьер", "+7 900 333-44-55", "Дмитрий Быстрый", "+7 900 444-55-66"),
        )
        cur.execute(
            """
            INSERT INTO orders (client_id, courier_id, description, delivery_address, status)
            VALUES
                (1, 1, 'Документы (2 шт.)', 'г. Тверь, ул. Ленина, 10', 'доставлен'),
                (2, 2, 'Посылка 3 кг', 'г. Тверь, пр-т Калинина, 5', 'в пути'),
                (3, NULL, 'Подарочный набор', 'г. Тверь, ул. Советская, 1', 'создан');
            """
        )
