import sqlite3
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "lab4.db"
INIT_SQL_PATH = BASE_DIR / "init_db.sql"

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def heading(text):
    print()
    print(text)


def show(conn, sql, params=()):
    rows = conn.execute(sql, params).fetchall()
    for row in rows:
        print(row)
    return rows


def main():
    if DB_PATH.exists():
        DB_PATH.unlink()

    conn = sqlite3.connect(DB_PATH, isolation_level=None)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(INIT_SQL_PATH.read_text(encoding="utf-8"))

    # 1. Создание таблиц
    heading("1. Создание таблиц (init_db.sql)")
    show(
        conn,
        "SELECT type, name FROM sqlite_master "
        "WHERE name NOT LIKE 'sqlite_%' ORDER BY type DESC, name",
    )

    # 2. INSERT
    heading("2. INSERT")
    platforms = ["PC", "PlayStation 5", "Xbox Series X", "Nintendo Switch", "Sega Dreamcast"]
    platform_ids = {}
    for name in platforms:
        cur = conn.execute("INSERT INTO platforms (name) VALUES (?)", (name,))
        platform_ids[name] = cur.lastrowid
    print("Вставлено платформ:", len(platforms))

    games = [
        ("The Witcher 3: Wild Hunt", "RPG", "PC", 9.8),
        ("Elden Ring", "Action RPG", "PC", 9.5),
        ("The Legend of Zelda: Breath of the Wild", "Adventure", "Nintendo Switch", 9.7),
        ("God of War Ragnarök", "Action-adventure", "PlayStation 5", 9.4),
        ("Forza Horizon 5", "Racing", "Xbox Series X", 9.2),
        ("Cyberpunk 2077", "RPG", "PC", 8.1),
        ("Super Mario Odyssey", "Platformer", "Nintendo Switch", 9.6),
        ("The Last of Us Part II", "Action-adventure", "PlayStation 5", 9.3),
    ]
    for title, genre, platform, rating in games:
        conn.execute(
            "INSERT INTO games (title, genre, platform_id, rating) VALUES (?, ?, ?, ?)",
            (title, genre, platform_ids[platform], rating),
        )
    print("Вставлено игр:", len(games))

    # 3. SELECT *
    heading("3. SELECT * FROM games")
    show(conn, "SELECT * FROM games")

    # 4. SELECT с WHERE
    heading("4. SELECT с WHERE (rating >= 9.5)")
    show(conn, "SELECT * FROM games WHERE rating >= 9.5")

    # 5. UPDATE
    heading("5. UPDATE")
    before = conn.execute("SELECT * FROM games WHERE id = ?", (6,)).fetchone()
    print("До обновления:", before)
    conn.execute("UPDATE games SET rating = ? WHERE id = ?", (8.6, 6))
    after = conn.execute("SELECT * FROM games WHERE id = ?", (6,)).fetchone()
    print("После обновления:", after)

    # 6. DELETE
    heading("6. DELETE")
    deleted = conn.execute("SELECT * FROM games WHERE id = ?", (8,)).fetchone()
    conn.execute("DELETE FROM games WHERE id = ?", (8,))
    print("Удалена запись:", deleted)

    # 7. ORDER BY
    heading("7. ORDER BY")
    print("По title (ASC):")
    show(conn, "SELECT id, title, rating FROM games ORDER BY title ASC")
    print("По rating (DESC):")
    show(conn, "SELECT id, title, rating FROM games ORDER BY rating DESC")

    # 8. LIMIT / OFFSET
    heading("8. LIMIT / OFFSET")
    print("Страница 1 (LIMIT 4 OFFSET 0):")
    show(
        conn,
        "SELECT id, title, rating FROM games "
        "ORDER BY rating DESC, id LIMIT 4 OFFSET 0",
    )
    print("Страница 2 (LIMIT 4 OFFSET 4):")
    show(
        conn,
        "SELECT id, title, rating FROM games "
        "ORDER BY rating DESC, id LIMIT 4 OFFSET 4",
    )

    # 9. LIKE
    heading("9. LIKE (title LIKE '%the%')")
    show(conn, "SELECT id, title FROM games WHERE title LIKE '%the%' ORDER BY id")

    # 10. BETWEEN
    heading("10. BETWEEN (rating BETWEEN 9.0 AND 9.6)")
    show(
        conn,
        "SELECT id, title, rating FROM games "
        "WHERE rating BETWEEN 9.0 AND 9.6 ORDER BY id",
    )

    # 11. IN
    heading("11. IN (genre IN ('RPG', 'Racing', 'Platformer'))")
    show(
        conn,
        "SELECT id, title, genre FROM games "
        "WHERE genre IN ('RPG', 'Racing', 'Platformer') ORDER BY id",
    )

    # 12. Агрегатные функции
    heading("12. Агрегатные функции")
    show(
        conn,
        "SELECT COUNT(*), ROUND(AVG(rating), 2), MAX(rating), "
        "MIN(rating), ROUND(SUM(rating), 1) FROM games",
    )

    # 13. GROUP BY
    heading("13. GROUP BY (по платформам)")
    show(
        conn,
        "SELECT p.name, COUNT(g.id), ROUND(AVG(g.rating), 2) "
        "FROM games g JOIN platforms p ON p.id = g.platform_id "
        "GROUP BY p.name ORDER BY p.name",
    )

    # 14. INNER JOIN
    heading("14. INNER JOIN")
    show(
        conn,
        "SELECT g.id, g.title, p.name, g.rating "
        "FROM games g INNER JOIN platforms p ON p.id = g.platform_id "
        "ORDER BY g.id",
    )

    # 15. LEFT JOIN
    heading("15. LEFT JOIN")
    show(
        conn,
        "SELECT p.name, g.title FROM platforms p "
        "LEFT JOIN games g ON g.platform_id = p.id ORDER BY p.id, g.id",
    )

    # 16. GROUP BY + HAVING
    heading("16. GROUP BY + HAVING")
    show(
        conn,
        "SELECT p.name, COUNT(g.id), ROUND(AVG(g.rating), 2) "
        "FROM games g JOIN platforms p ON p.id = g.platform_id "
        "GROUP BY p.name "
        "HAVING COUNT(g.id) >= 2 AND ROUND(AVG(g.rating), 2) >= 9.3 "
        "ORDER BY p.name",
    )

    # 17. Подзапрос
    heading("17. Подзапрос")
    show(
        conn,
        "SELECT id, title, rating FROM games "
        "WHERE rating > (SELECT ROUND(AVG(rating), 2) FROM games) ORDER BY id",
    )

    # 18. Транзакция
    heading("18. Транзакция")
    print("Игр до транзакции:", conn.execute("SELECT COUNT(*) FROM games").fetchone()[0])
    conn.execute("BEGIN")
    print("BEGIN")
    conn.execute(
        "INSERT INTO games (title, genre, platform_id, rating) VALUES (?, ?, ?, ?)",
        ("Transaction Demo", "Arcade", platform_ids["PC"], 7.5),
    )
    print("Игр внутри транзакции:", conn.execute("SELECT COUNT(*) FROM games").fetchone()[0])
    conn.execute("ROLLBACK")
    print("ROLLBACK, игр после отката:", conn.execute("SELECT COUNT(*) FROM games").fetchone()[0])

    conn.execute("BEGIN")
    print("BEGIN")
    conn.execute(
        "INSERT INTO games (title, genre, platform_id, rating) VALUES (?, ?, ?, ?)",
        ("Portal 2", "Puzzle", platform_ids["PC"], 9.5),
    )
    print("Игр внутри транзакции:", conn.execute("SELECT COUNT(*) FROM games").fetchone()[0])
    conn.execute("COMMIT")
    print("COMMIT, игр после фиксации:", conn.execute("SELECT COUNT(*) FROM games").fetchone()[0])

    # 19. Индекс
    heading("19. Индекс")
    for row in conn.execute(
        "EXPLAIN QUERY PLAN SELECT * FROM games WHERE title = 'Elden Ring'"
    ):
        print(row)

    conn.close()


if __name__ == "__main__":
    main()
