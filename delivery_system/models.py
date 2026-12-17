"""
Модели данных для системы учёта доставки заказов.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Client:
    id: int
    name: str
    phone: str
    address: str


@dataclass
class Courier:
    id: int
    name: str
    phone: str


@dataclass
class Order:
    id: int
    client_id: int
    client_name: str
    courier_id: Optional[int]
    courier_name: Optional[str]
    description: str
    delivery_address: str
    status: str
    created_at: str