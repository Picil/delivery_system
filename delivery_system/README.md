# Система учёта доставки заказов (учебный проект, УП.01)

Репозиторий: https://github.com/Picil/delivery_system

GUI-приложение на Python (Tkinter) для учёта заказов и доставки с хранением данных в **MySQL**.

## Возможности
- Добавление клиентов, курьеров и заказов
- Просмотр списков и удаление записей
- Поиск заказов по номеру/имени клиента
- Изменение статуса доставки (создан, в пути, доставлен, отменён)
- Назначение курьера на заказ
- Хранение данных в MySQL (БД `delivery_db`)

## Требования
- Python 3.10+
- MySQL Server
- Пакет `PyMySQL` (`pip install PyMySQL`)

## Настройка БД
1. Создайте БД в MySQL, например:
   ```sql
   CREATE DATABASE delivery_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
2. В файле `database.py` укажите параметры подключения (`DB_CONFIG`: host, user, password, database).

## Запуск
```bash
cd delivery_system
py main.py
```

При первом запуске таблицы создаются автоматически (`init_db()`), если БД и доступ есть. При пустой таблице клиентов добавляются демо-данные (`seed_demo_data()`).

## Структура
- `main.py` — Tkinter GUI
- `database.py` — подключение и создание таблиц MySQL
- `models.py` — модели данных
- `services.py` — бизнес-логика