"""
Модуль работы с базой данных PostgreSQL.
CRUD-операции для кафе и бронирований.
"""

import psycopg2
from psycopg2 import sql, extras
from config import DB_CONFIG


def get_connection(dbname=None):
    """Получить соединение с PostgreSQL."""
    config = DB_CONFIG.copy()
    if dbname:
        config['database'] = dbname
    return psycopg2.connect(
        host=config['host'],
        port=config['port'],
        user=config['user'],
        password=config['password'],
        database=config.get('database', 'postgres') if not dbname else dbname,
    )


def init_db():
    """Инициализация базы данных: создание БД и таблиц."""
    try:
        conn = get_connection(dbname='postgres')
        conn.autocommit = True
        cur = conn.cursor()

        cur.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (DB_CONFIG['database'],)
        )
        if not cur.fetchone():
            cur.execute(
                sql.SQL("CREATE DATABASE {}").format(
                    sql.Identifier(DB_CONFIG['database'])
                )
            )
            print(f"База данных '{DB_CONFIG['database']}' создана.")

        cur.close()
        conn.close()
    except psycopg2.Error as e:
        raise ConnectionError(f"Ошибка подключения к PostgreSQL: {e}")

    conn = get_connection(dbname=DB_CONFIG['database'])
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS cafes (
            id              SERIAL PRIMARY KEY,
            name            VARCHAR(200) NOT NULL,
            manager_name    VARCHAR(200) NOT NULL,
            admin_name      VARCHAR(200) NOT NULL,
            seats_count     INTEGER NOT NULL CHECK (seats_count > 0),
            admin_phone     VARCHAR(20) NOT NULL
        );
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS reservations (
            id                  SERIAL PRIMARY KEY,
            cafe_id             INTEGER NOT NULL REFERENCES cafes(id) ON DELETE CASCADE,
            guest_name          VARCHAR(200) NOT NULL,
            guest_phone         VARCHAR(20) NOT NULL,
            reservation_date    DATE NOT NULL,
            reservation_time    TIME NOT NULL,
            guests_count        INTEGER NOT NULL DEFAULT 1 CHECK (guests_count > 0),
            reservation_type    VARCHAR(20) NOT NULL DEFAULT 'Стандарт',
            notes               TEXT DEFAULT '',
            created_at          TIMESTAMP DEFAULT NOW()
        );
    """)

    conn.commit()
    cur.close()
    conn.close()
    print("Таблицы успешно инициализированы.")


def add_cafe(name, manager_name, admin_name, seats_count, admin_phone):
    """Добавить кафе."""
    conn = get_connection(dbname=DB_CONFIG['database'])
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO cafes (name, manager_name, admin_name, seats_count, admin_phone)
           VALUES (%s, %s, %s, %s, %s) RETURNING id""",
        (name, manager_name, admin_name, seats_count, admin_phone)
    )
    cafe_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return cafe_id


def get_all_cafes():
    """Получить все кафе."""
    conn = get_connection(dbname=DB_CONFIG['database'])
    cur = conn.cursor(cursor_factory=extras.DictCursor)
    cur.execute("SELECT * FROM cafes ORDER BY name")
    rows = cur.fetchall()
    result = [dict(row) for row in rows]
    cur.close()
    conn.close()
    return result


def get_cafe_by_id(cafe_id):
    """Получить кафе по ID."""
    conn = get_connection(dbname=DB_CONFIG['database'])
    cur = conn.cursor(cursor_factory=extras.DictCursor)
    cur.execute("SELECT * FROM cafes WHERE id = %s", (cafe_id,))
    row = cur.fetchone()
    result = dict(row) if row else None
    cur.close()
    conn.close()
    return result


def update_cafe(cafe_id, name, manager_name, admin_name, seats_count, admin_phone):
    """Обновить данные кафе."""
    conn = get_connection(dbname=DB_CONFIG['database'])
    cur = conn.cursor()
    cur.execute(
        """UPDATE cafes
           SET name = %s, manager_name = %s, admin_name = %s,
               seats_count = %s, admin_phone = %s
           WHERE id = %s""",
        (name, manager_name, admin_name, seats_count, admin_phone, cafe_id)
    )
    conn.commit()
    cur.close()
    conn.close()


def delete_cafe(cafe_id):
    """Удалить кафе (и все его бронирования — CASCADE)."""
    conn = get_connection(dbname=DB_CONFIG['database'])
    cur = conn.cursor()
    cur.execute("DELETE FROM cafes WHERE id = %s", (cafe_id,))
    conn.commit()
    cur.close()
    conn.close()


def add_reservation(cafe_id, guest_name, guest_phone, reservation_date,
                    reservation_time, guests_count, reservation_type, notes):
    """Добавить бронирование."""
    conn = get_connection(dbname=DB_CONFIG['database'])
    cur = conn.cursor()
    cur.execute(
        """INSERT INTO reservations
           (cafe_id, guest_name, guest_phone, reservation_date,
            reservation_time, guests_count, reservation_type, notes)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id""",
        (cafe_id, guest_name, guest_phone, reservation_date,
         reservation_time, guests_count, reservation_type, notes)
    )
    res_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return res_id


def get_reservations(cafe_id=None):
    """Получить бронирования (все или по конкретному кафе)."""
    conn = get_connection(dbname=DB_CONFIG['database'])
    cur = conn.cursor(cursor_factory=extras.DictCursor)

    if cafe_id:
        cur.execute(
            """SELECT r.*, c.name AS cafe_name
               FROM reservations r
               JOIN cafes c ON r.cafe_id = c.id
               WHERE r.cafe_id = %s
               ORDER BY r.reservation_date, r.reservation_time""",
            (cafe_id,)
        )
    else:
        cur.execute(
            """SELECT r.*, c.name AS cafe_name
               FROM reservations r
               JOIN cafes c ON r.cafe_id = c.id
               ORDER BY r.reservation_date, r.reservation_time"""
        )

    rows = cur.fetchall()
    result = [dict(row) for row in rows]
    cur.close()
    conn.close()
    return result


def delete_reservation(reservation_id):
    """Удалить бронирование."""
    conn = get_connection(dbname=DB_CONFIG['database'])
    cur = conn.cursor()
    cur.execute("DELETE FROM reservations WHERE id = %s", (reservation_id,))
    conn.commit()
    cur.close()
    conn.close()


def search_cafes(query, field='all', only_with_reservations=False):
    """
    Поиск кафе по указанному полю.
    field: 'name', 'manager', 'admin', 'all'
    """
    conn = get_connection(dbname=DB_CONFIG['database'])
    cur = conn.cursor(cursor_factory=extras.DictCursor)

    like_query = f"%{query}%"

    base_sql = "SELECT DISTINCT c.* FROM cafes c"
    conditions = []

    if only_with_reservations:
        base_sql += " INNER JOIN reservations r ON c.id = r.cafe_id"

    if query.strip():
        if field == 'name':
            conditions.append("c.name ILIKE %s")
        elif field == 'manager':
            conditions.append("c.manager_name ILIKE %s")
        elif field == 'admin':
            conditions.append("c.admin_name ILIKE %s")
        else:  # 'all'
            conditions.append(
                "(c.name ILIKE %s OR c.manager_name ILIKE %s "
                "OR c.admin_name ILIKE %s OR c.admin_phone ILIKE %s)"
            )

    if conditions:
        base_sql += " WHERE " + " AND ".join(conditions)

    base_sql += " ORDER BY c.name"

    params = []
    if query.strip():
        if field == 'all':
            params = [like_query, like_query, like_query, like_query]
        else:
            params = [like_query]

    cur.execute(base_sql, params)
    rows = cur.fetchall()
    result = [dict(row) for row in rows]
    cur.close()
    conn.close()
    return result
