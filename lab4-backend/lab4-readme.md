# Лабораторная работа №4. Основы SQL. Работа с SQLite

**Вариант:** 12 — Игры (`games`) и платформы (`platforms`)
**Выполнил:** Слукин Юрий Алексеевич
**Группа:** ПИЖ-б-о-25-2
**СУБД:** SQLite 3 (модуль `sqlite3` языка Python 3)

## 1. Цель работы

Освоить базовые операции языка SQL и научиться работать с реляционной базой данных SQLite: создавать таблицы, наполнять их данными, выполнять выборку, фильтрацию, сортировку, пагинацию, агрегацию, обновление и удаление записей. Освоить продвинутые возможности SQL: внешние ключи, соединения `JOIN`, группировку с `HAVING`, подзапросы, транзакции и индексы.

## 2. Теоретическое обоснование

**SQL** (Structured Query Language) — декларативный язык структурированных запросов для работы с реляционными базами данных. Позволяет создавать структуру БД (DDL: `CREATE TABLE`, `CREATE INDEX`), манипулировать данными (DML: `SELECT`, `INSERT`, `UPDATE`, `DELETE`), управлять доступом (DCL) и транзакциями (TCL: `BEGIN`, `COMMIT`, `ROLLBACK`).

**SQLite** — встроенная реляционная СУБД, хранящая всю базу данных в одном локальном файле и не требующая отдельного сервера. Поддерживает основные типы данных (`INTEGER`, `REAL`, `TEXT`, `BLOB`, `NULL`), ограничения целостности (`NOT NULL`, `UNIQUE`, `CHECK`, `PRIMARY KEY`, `FOREIGN KEY`), индексы и транзакции. В отличие от PostgreSQL и MySQL у SQLite нет сетевого доступа и ограничена конкурентная запись, зато для учебных и локальных задач она удобна: достаточно одного файла `lab4.db`.

**Основные команды:** `CREATE TABLE` создаёт таблицу, `INSERT` добавляет строки, `SELECT` выбирает данные (с `WHERE`, `ORDER BY`, `LIMIT/OFFSET`, `LIKE`, `BETWEEN`, `IN`, `GROUP BY`, `HAVING`, `JOIN`, подзапросами и агрегатными функциями `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`), `UPDATE` изменяет записи, `DELETE` удаляет их. Для безопасности используются параметризованные запросы с `?`-плейсхолдерами, предотвращающие SQL-инъекции.

## 3. Выполнение практического примера

Практическая часть выполнена на Python со встроенным модулем `sqlite3` (дополнительные зависимости не требуются). Используется тот же SQL и тот же файл БД, что и в примере из методички.

### Команды для запуска

```bash
cd lab4-sql-basics
python db.py
```

После запуска создаётся файл `lab4.db`, полный вывод сохраняется в `output.txt` (запуск: `python db.py > output.txt` или `python db.py | Tee-Object -FilePath output.txt` в PowerShell).

### Структура проекта

```text
lab4-sql-basics/
├── init_db.sql          # создание таблиц, внешнего ключа и индекса
├── db.py                # основной скрипт (все уровни задания, 19 шагов)
├── .gitignore           # lab4.db не коммитится
├── README.md            # этот отчёт
├── lab4.db              # файл БД SQLite (создаётся при запуске)
└── screenshots/         # скриншоты вывода Windows Terminal (01…19)
```

### Схема базы данных (`init_db.sql`)

```sql
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS platforms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    genre TEXT NOT NULL,
    platform_id INTEGER NOT NULL,
    rating REAL NOT NULL,
    FOREIGN KEY (platform_id) REFERENCES platforms (id)
);

CREATE INDEX IF NOT EXISTS idx_games_title ON games (title);
```

![Создание таблиц](screenshots/01-create-table.png)

## 4. Выполнение индивидуального задания (вариант 12)

### 4.1. Задание 1. Базовый уровень

Сущность варианта — **Игры** (`games`): `id, title, genre, platform_id, rating`. Создана таблица, выполнены `INSERT` (5 платформ и 8 игр), `SELECT *`, `SELECT … WHERE`, `UPDATE` одной записи и `DELETE` одной записи.

#### INSERT — вставка данных

```python
platforms = ["PC", "PlayStation 5", "Xbox Series X", "Nintendo Switch", "Sega Dreamcast"]
conn.execute("INSERT INTO platforms (name) VALUES (?)", (name,))
conn.execute(
    "INSERT INTO games (title, genre, platform_id, rating) VALUES (?, ?, ?, ?)",
    (title, genre, platform_ids[platform], rating),
)
```

Вставлено 5 платформ и 8 игр (The Witcher 3: Wild Hunt, Elden Ring, Zelda: Breath of the Wild, God of War Ragnarök, Forza Horizon 5, Cyberpunk 2077, Super Mario Odyssey, The Last of Us Part II).

![INSERT — вставка данных](screenshots/02-insert.png)

#### SELECT * — все записи

```sql
SELECT * FROM games;
```

![SELECT * — все записи](screenshots/03-select-all.png)

#### SELECT с WHERE — фильтрация

```sql
SELECT * FROM games WHERE rating >= 9.5;
```

![SELECT с WHERE](screenshots/04-select-where.png)

#### UPDATE — обновление одной записи

```python
conn.execute("UPDATE games SET rating = ? WHERE id = ?", (8.6, 6))
# Cyberpunk 2077: рейтинг изменён с 8.1 на 8.6
```

![UPDATE — обновление записи](screenshots/05-update.png)

#### DELETE — удаление одной записи

```python
conn.execute("DELETE FROM games WHERE id = ?", (8,))
# Удалена игра The Last of Us Part II
```

![DELETE — удаление записи](screenshots/06-delete.png)

### 4.2. Задание 2. Средний уровень

Выполнены сортировка (`ORDER BY`), пагинация (`LIMIT/OFFSET`), поиск по подстроке (`LIKE`), диапазон (`BETWEEN`), список значений (`IN`), агрегатные функции и группировка (`GROUP BY`).

#### ORDER BY — сортировка по названию (ASC) и рейтингу (DESC)

```sql
SELECT id, title, rating FROM games ORDER BY title ASC;
SELECT id, title, rating FROM games ORDER BY rating DESC;
```

![ORDER BY — сортировка](screenshots/07-order-by.png)

#### LIMIT / OFFSET — пагинация (2 страницы по 4 записи)

```sql
SELECT id, title, rating FROM games ORDER BY rating DESC, id LIMIT 4 OFFSET 0;
SELECT id, title, rating FROM games ORDER BY rating DESC, id LIMIT 4 OFFSET 4;
```

![LIMIT / OFFSET — пагинация](screenshots/08-limit-offset.png)

#### LIKE — поиск по подстроке

```sql
SELECT id, title FROM games WHERE title LIKE '%the%' ORDER BY id;
```

![LIKE — поиск по подстроке](screenshots/09-like.png)

#### BETWEEN — диапазон значений

```sql
SELECT id, title, rating FROM games
WHERE rating BETWEEN 9.0 AND 9.6 ORDER BY id;
```

![BETWEEN — диапазон](screenshots/10-between.png)

#### IN — список значений

```sql
SELECT id, title, genre FROM games
WHERE genre IN ('RPG', 'Racing', 'Platformer') ORDER BY id;
```

![IN — список значений](screenshots/11-in.png)

#### Агрегатные функции (COUNT, AVG, MAX, MIN, SUM)

```sql
SELECT COUNT(*), ROUND(AVG(rating), 2), MAX(rating), MIN(rating), ROUND(SUM(rating), 1)
FROM games;
```

Результат: `(7, 9.4, 9.8, 8.6, 65.8)`.

![Агрегатные функции](screenshots/12-aggregate.png)

#### GROUP BY — группировка по платформе

```sql
SELECT p.name, COUNT(g.id), ROUND(AVG(g.rating), 2)
FROM games g JOIN platforms p ON p.id = g.platform_id
GROUP BY p.name ORDER BY p.name;
```

![GROUP BY — группировка](screenshots/13-group-by.png)

### 4.3. Задание 3. Продвинутый уровень

Реализованы вторая таблица `platforms` со связью «один-ко-многим» (`games.platform_id → platforms.id`), `INNER JOIN`, `LEFT JOIN`, `GROUP BY + HAVING`, подзапрос, транзакции (`BEGIN`, `COMMIT`, `ROLLBACK`), индекс и проверка плана запроса через `EXPLAIN QUERY PLAN`.

#### INNER JOIN — игры вместе с платформами

```sql
SELECT g.id, g.title, p.name, g.rating
FROM games g INNER JOIN platforms p ON p.id = g.platform_id
ORDER BY g.id;
```

![INNER JOIN](screenshots/14-inner-join.png)

#### LEFT JOIN — все платформы, включая платформы без игр

```sql
SELECT p.name, g.title FROM platforms p
LEFT JOIN games g ON g.platform_id = p.id ORDER BY p.id, g.id;
```

`Sega Dreamcast` остаётся в выборке со значением `NULL` для игры — это демонстрирует отличие `LEFT JOIN` от `INNER JOIN`.

![LEFT JOIN](screenshots/15-left-join.png)

#### GROUP BY + HAVING — платформы с 2+ играми и средним рейтингом ≥ 9.3

```sql
SELECT p.name, COUNT(g.id), ROUND(AVG(g.rating), 2)
FROM games g JOIN platforms p ON p.id = g.platform_id
GROUP BY p.name
HAVING COUNT(g.id) >= 2 AND ROUND(AVG(g.rating), 2) >= 9.3
ORDER BY p.name;
```

![GROUP BY + HAVING](screenshots/16-group-having.png)

#### Подзапрос — игры с рейтингом выше среднего

```sql
SELECT id, title, rating FROM games
WHERE rating > (SELECT ROUND(AVG(rating), 2) FROM games) ORDER BY id;
```

Средний рейтинг по всем играм — `9.4`, поэтому в выборку попадают игры с рейтингом строго выше `9.4`.

![Подзапрос](screenshots/17-subquery.png)

#### Транзакция — BEGIN, ROLLBACK, COMMIT

```python
# 1. ROLLBACK: вставка отменяется
conn.execute("BEGIN")
conn.execute("INSERT INTO games ... VALUES ('Transaction Demo', 'Arcade', PC, 7.5, 2026)")
# игр внутри транзакции: 8
conn.execute("ROLLBACK")
# после отката: снова 7

# 2. COMMIT: вставка сохраняется
conn.execute("BEGIN")
conn.execute("INSERT INTO games ... VALUES ('Portal 2', 'Puzzle', PC, 9.5, 2011)")
# игр внутри транзакции: 8
conn.execute("COMMIT")
# после фиксации: 8
```

![Транзакция](screenshots/18-transaction.png)

#### Индекс — проверка плана запроса

Индекс `idx_games_title` создаётся в `init_db.sql`. Проверка через `EXPLAIN QUERY PLAN` показывает, что поиск по названию использует индекс:

```sql
EXPLAIN QUERY PLAN SELECT * FROM games WHERE title = 'Elden Ring';
-- (3, 0, 62, 'SEARCH games USING INDEX idx_games_title (title=?)')
```

![Индекс и EXPLAIN QUERY PLAN](screenshots/19-index.png)

## 5. Ответы на контрольные вопросы

**1. Что такое SQL? Для чего он используется?**
SQL (Structured Query Language) — декларативный язык запросов к реляционным базам данных. Он используется для создания структуры БД (DDL: `CREATE TABLE`, `CREATE INDEX`, `ALTER TABLE`), работы с данными (DML: `SELECT`, `INSERT`, `UPDATE`, `DELETE`), управления доступом (DCL: `GRANT`, `REVOKE`) и транзакциями (TCL: `BEGIN`, `COMMIT`, `ROLLBACK`). Запрос описывает, *какой результат* нужен, а СУБД сама выбирает способ его получения.

**2. Что такое SQLite? Чем он отличается от PostgreSQL/MySQL?**
SQLite — встроенная (embedded) реляционная СУБД, которая хранит всю базу в одном локальном файле и не требует отдельного сервера. PostgreSQL и MySQL — клиент-серверные СУБД с сетевым доступом, конкурентной записью, пользователями и правами, масштабированием. SQLite проще, не требует установки и настройки сервера, идеальна для локальных и учебных задач (файл `lab4.db`), но не подходит для высоконагруженных многопользовательских систем.

**3. Какие основные типы данных в SQLite?**
Основные типы (точнее, «сродства» типов, type affinity): `INTEGER` (целые, например `42`), `REAL` (числа с плавающей точкой, `9.8`), `TEXT` (строки, `'RPG'`), `BLOB` (бинарные данные), `NULL` (отсутствие значения). Типизация в SQLite динамическая: можно записать строку в колонку `INTEGER`, но лучше соблюдать типы для читаемости и совместимости.

**4. Как создать таблицу? Что такое PRIMARY KEY?**
Таблица создаётся командой `CREATE TABLE`:
```sql
CREATE TABLE games (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    genre TEXT NOT NULL,
    platform_id INTEGER NOT NULL,
    rating REAL NOT NULL
);
```
`PRIMARY KEY` — первичный ключ, уникальный идентификатор строки: значения не повторяются и не могут быть `NULL`. В SQLite `INTEGER PRIMARY KEY` является псевдонимом скрытого `rowid`.

**5. Как вставить данные? Что делает INSERT?**
`INSERT` добавляет одну или несколько строк в таблицу. Можно вставлять несколько строк одним запросом, а из Python — через `executemany`:
```sql
INSERT INTO games (title, genre, platform_id, rating)
VALUES ('Elden Ring', 'Action RPG', 1, 9.5);
```
```python
conn.execute(
    "INSERT INTO games (title, genre, platform_id, rating) VALUES (?, ?, ?, ?)",
    (title, genre, platform_id, rating),
)
```
В работе так вставлено 5 платформ и 8 игр.

**6. Как выбрать все данные из таблицы?**
`SELECT * FROM games;` — звёздочка означает все столбцы. Можно перечислить нужные столбцы: `SELECT id, title, rating FROM games;`.

**7. Как выбрать данные с условием? Что такое WHERE?**
`WHERE` задаёт условие фильтрации строк. Например: `SELECT * FROM games WHERE rating >= 9.5;`. Поддерживаются операторы `=`, `!=`/`<>`, `>`, `<`, `>=`, `<=`, `BETWEEN`, `IN`, `LIKE`, `IS NULL`, а также логические `AND`, `OR`, `NOT`.

**8. Как обновить данные? Что делает UPDATE?**
`UPDATE` изменяет значения указанных столбцов в строках, подходящих под `WHERE`:
```sql
UPDATE games SET rating = 8.6 WHERE id = 6;
```
В работе так изменён рейтинг `Cyberpunk 2077`. Без `WHERE` обновятся все строки таблицы. В Python используются параметры `?`: `conn.execute("UPDATE games SET rating = ? WHERE id = ?", (8.6, 6))`.

**9. Как удалить данные? Что делает DELETE?**
`DELETE` удаляет строки, удовлетворяющие условию:
```sql
DELETE FROM games WHERE id = 8;
```
В работе так удалена игра `The Last of Us Part II`. `DELETE FROM games;` без `WHERE` очищает всю таблицу. Ограничение `FOREIGN KEY` не позволит удалить платформу, пока на неё ссылаются игры.

**10. Что такое AUTOINCREMENT?**
`AUTOINCREMENT` — ключевое слово в SQLite, которое можно использовать только с `INTEGER PRIMARY KEY`. Оно гарантирует, что новый `id` будет строго больше любого ранее использованного (даже если строки удаляли). Без `AUTOINCREMENT` SQLite использует `rowid` и может выдать `max(id) + 1`, повторно используя освободившиеся значения. Служебные значения хранятся в таблице `sqlite_sequence`.

**11. Как отсортировать данные? Что делает ORDER BY?**
`ORDER BY` сортирует результат запроса. По умолчанию — по возрастанию (`ASC`), для убывания указывают `DESC`. Можно сортировать по нескольким полям:
```sql
SELECT id, title, rating FROM games ORDER BY title ASC;
SELECT id, title, rating FROM games ORDER BY rating DESC;
```

**12. Как ограничить количество строк? Что такое LIMIT и OFFSET?**
`LIMIT n` возвращает не более `n` строк, `OFFSET m` пропускает первые `m` строк. Вместе они реализуют пагинацию: `LIMIT 4 OFFSET 0` — первая страница, `LIMIT 4 OFFSET 4` — вторая. Для стабильного порядка нужен `ORDER BY`, например `ORDER BY rating DESC, id`.

**13. Как реализовать поиск по подстроке? Что такое LIKE?**
`LIKE` сравнивает строку с шаблоном: `%` означает любую последовательность символов (в том числе пустую), `_` — ровно один символ. Пример: `SELECT id, title FROM games WHERE title LIKE '%the%';`. По умолчанию `LIKE` нечувствителен к регистру для латинских букв (ASCII); для кириллицы регистр нужно приводить отдельно (например, с ICU или функцией).

**14. Как выбрать данные в диапазоне? Что такое BETWEEN?**
`BETWEEN a AND b` проверяет, что значение находится в диапазоне **включительно** (границы входят). Пример: `SELECT id, title, rating FROM games WHERE rating BETWEEN 9.0 AND 9.6 ORDER BY id;`. Эквивалент: `rating >= 9.0 AND rating <= 9.6`.

**15. Как выбрать данные из списка? Что такое IN?**
`IN (...)` проверяет, совпадает ли значение с одним из перечисленных. Пример: `SELECT id, title, genre FROM games WHERE genre IN ('RPG', 'Racing', 'Platformer') ORDER BY id;`. В `IN` также можно использовать подзапрос.

**16. Какие агрегатные функции вы знаете?**
`COUNT(*)` — количество строк, `SUM(x)` — сумма значений, `AVG(x)` — среднее арифметическое, `MIN(x)` — минимум, `MAX(x)` — максимум. Они вычисляют одно значение по группе строк или по всей таблице. В работе: `SELECT COUNT(*), ROUND(AVG(rating), 2), MAX(rating), MIN(rating), ROUND(SUM(rating), 1) FROM games;`.

**17. Что такое GROUP BY? Для чего используется?**
`GROUP BY` группирует строки с одинаковыми значениями указанных столбцов в одну группу, чтобы к каждой группе применить агрегатные функции. Пример из работы:
```sql
SELECT p.name, COUNT(g.id), ROUND(AVG(g.rating), 2)
FROM games g JOIN platforms p ON p.id = g.platform_id
GROUP BY p.name ORDER BY p.name;
```
Запрос возвращает количество игр и средний рейтинг для каждой платформы.

**18. Чем отличается WHERE от HAVING?**
`WHERE` фильтрует отдельные строки **до** группировки и не может использовать агрегатные функции. `HAVING` фильтрует уже сгруппированные результаты **после** `GROUP BY` и обычно содержит условия на агрегаты:
```sql
SELECT p.name, COUNT(g.id), ROUND(AVG(g.rating), 2)
FROM games g JOIN platforms p ON p.id = g.platform_id
GROUP BY p.name
HAVING COUNT(g.id) >= 2 AND ROUND(AVG(g.rating), 2) >= 9.3;
```

**19. Как реализовать пагинацию через SQL?**
Пагинация — постраничный вывод результатов с помощью `LIMIT` и `OFFSET`. Для стабильного результата обязательна сортировка:
```sql
SELECT id, title, rating FROM games ORDER BY rating DESC, id LIMIT 4 OFFSET 0; -- стр. 1
SELECT id, title, rating FROM games ORDER BY rating DESC, id LIMIT 4 OFFSET 4; -- стр. 2
```
В больших таблицах вместо `OFFSET` применяют «keyset-пагинацию» по последнему значению сортировки, но базовый способ — `LIMIT/OFFSET`.

**20. Как избежать SQL-инъекций? Что такое параметризованные запросы?**
SQL-инъекция — внедрение вредоносного SQL через пользовательский ввод при склейке строк. Чтобы её избежать, нельзя подставлять данные в запрос конкатенацией; нужно использовать параметризованные запросы с плейсхолдерами `?` (или именованными `:name`), а значения передавать отдельно:
```python
conn.execute("SELECT * FROM games WHERE rating > ?", (value,))
```
Драйвер сам экранирует значения, и они воспринимаются только как данные, а не как часть SQL-кода. Дополнительно проверяют входные данные и используют наименьшие права доступа.

**21. Что такое FOREIGN KEY? Зачем нужен?**
`FOREIGN KEY` — внешний ключ, ссылка на первичный ключ другой таблицы. Он обеспечивает ссылочную целостность: нельзя вставить строку со ссылкой на несуществующую запись и нельзя удалить родительскую запись, если на неё ссылаются дочерние (поведение задаётся `ON DELETE`/`ON UPDATE`). В работе:
```sql
FOREIGN KEY (platform_id) REFERENCES platforms (id)
```
В SQLite внешние ключи включаются отдельно: `PRAGMA foreign_keys = ON;`.

**22. Что такое JOIN? Какие виды JOIN вы знаете?**
`JOIN` объединяет строки двух таблиц по условию связи (`ON g.platform_id = p.id`). Виды: `INNER JOIN` (только совпадающие строки), `LEFT JOIN` (все строки левой таблицы + совпадения из правой), `RIGHT JOIN` (все строки правой), `FULL OUTER JOIN` (все строки обеих), `CROSS JOIN` (декартово произведение). В SQLite поддерживаются `INNER`, `LEFT`, `CROSS`, а начиная с 3.39 — также `RIGHT` и `FULL OUTER`; в работе использованы `INNER JOIN` и `LEFT JOIN`.

**23. Чем отличается INNER JOIN от LEFT JOIN?**
`INNER JOIN` возвращает только строки, для которых есть соответствие в обеих таблицах. `LEFT JOIN` сохраняет все строки левой таблицы, а если пары в правой нет, подставляет `NULL`. В работе `LEFT JOIN` позволил увидеть платформу `Sega Dreamcast`, у которой нет игр: её строка осталась с `NULL` вместо названия игры, а `INNER JOIN` такие платформы отбрасывает.

**24. Что такое подзапрос? Приведите пример.**
Подзапрос — это `SELECT` внутри другого SQL-запроса. В работе использован скалярный подзапрос:
```sql
SELECT id, title, rating FROM games
WHERE rating > (SELECT ROUND(AVG(rating), 2) FROM games)
ORDER BY id;
```
Внутренний запрос вычисляет средний рейтинг (`9.4`), внешний выбирает игры с рейтингом выше среднего. Подзапросы также применяются с `IN`, `EXISTS` и в `FROM`.

**25. Что такое транзакция? Что делают BEGIN, COMMIT, ROLLBACK?**
Транзакция — группа операций, выполняемая как единое целое (атомарно): либо все изменения применяются, либо ни одно. `BEGIN` начинает транзакцию, `COMMIT` сохраняет изменения, `ROLLBACK` отменяет все изменения с момента `BEGIN`. В работе показаны оба сценария: после `ROLLBACK` вставленная `Transaction Demo` исчезла (количество игр вернулось с 8 к 7), а после `COMMIT` игра `Portal 2` сохранилась (итоговое количество — 8).

**26. Что такое индекс? Зачем нужен? Как создать?**
Индекс — дополнительная структура (обычно B-дерево), ускоряющая поиск, соединение и сортировку по столбцу. Создаётся командой:
```sql
CREATE INDEX IF NOT EXISTS idx_games_title ON games (title);
```
Плата за индекс — дополнительное место на диске и замедление `INSERT`/`UPDATE`/`DELETE`. В работе `EXPLAIN QUERY PLAN` подтвердил, что поиск по `title` использует индекс: `SEARCH games USING INDEX idx_games_title (title=?)`.

**27. Как организовать миграции БД?**
Миграция — версионируемое изменение схемы БД отдельным SQL-скриптом. В проекте схема вынесена в `init_db.sql`, который выполняется при инициализации через `conn.executescript(...)`. В реальных проектах миграции нумеруют (`001_init.sql`, `002_add_index.sql`), применяют по порядку и фиксируют применённые версии в служебной таблице; используют инструменты вроде Flyway, Liquibase, Alembic. Это позволяет разворачивать и обновлять схему на разных окружениях воспроизводимо.

**28. Что такое нормализация? Какие нормальные формы вы знаете?**
Нормализация — процесс устранения дублирования и аномалий хранения за счёт разбиения таблиц на связанные. Основные нормальные формы:
- **1NF** — атомарные значения, нет повторяющихся групп/списков в ячейке;
- **2NF** — 1NF + отсутствие частичной зависимости неключевого атрибута от части составного первичного ключа;
- **3NF** — 2NF + отсутствие транзитивных зависимостей (неключевой атрибут зависит только от ключей);
- **BCNF** — любая детерминанта является кандидатным ключом;
- **4NF/5NF** — устранение многозначных зависимостей и зависимостей соединения.
В работе таблица `platforms` вынесена отдельно, а в `games` хранится только `platform_id`, а не название платформы в каждой строке — это уменьшает дублирование и соответствует идеям нормализации.

**29. Как оптимизировать SQL-запросы?**
Основные приёмы: создавать индексы на столбцах из `WHERE`, `JOIN`, `ORDER BY` и группировки; выбирать нужные столбцы вместо `SELECT *`; анализировать план через `EXPLAIN QUERY PLAN` и убеждаться, что используется `SEARCH ... USING INDEX`, а не `SCAN`; не применять функции/выражения к индексированному столбцу в `WHERE`; использовать `LIMIT` и keyset-пагинацию для больших выборок; применять параметризованные запросы; объединять массовые вставки в транзакцию; поддерживать актуальную статистику (`ANALYZE`); избегать N+1 запросов; следить за типами данных и нормализацией схемы.

**30. Что такое EXPLAIN? Как использовать для анализа запросов?**
`EXPLAIN` показывает план выполнения запроса. В SQLite `EXPLAIN` выводит байткод виртуальной машины VDBE, а `EXPLAIN QUERY PLAN` — компактное дерево шагов выполнения. Использование:
```sql
EXPLAIN QUERY PLAN SELECT * FROM games WHERE title = 'Elden Ring';
-- (3, 0, 62, 'SEARCH games USING INDEX idx_games_title (title=?)')
```
`SEARCH ... USING INDEX` означает, что используется индекс, `SCAN` — полный перебор таблицы. По плану можно понять, какие индексы нужны и почему запрос медленный, и оптимизировать его.

## 6. Вывод

В ходе работы создана база данных SQLite `lab4.db` с двумя связанными таблицами `platforms` и `games` (связь «один-ко-многим» через `FOREIGN KEY`). Освоены и применены на практике основные операции SQL: `CREATE TABLE`, `INSERT`, `SELECT` с `WHERE`, `UPDATE`, `DELETE`, сортировка `ORDER BY`, пагинация `LIMIT/OFFSET`, поиск `LIKE`, диапазоны `BETWEEN`, списки `IN`, агрегатные функции, `GROUP BY`, `GROUP BY + HAVING`, соединения `INNER JOIN` и `LEFT JOIN`, подзапросы, транзакции `BEGIN/COMMIT/ROLLBACK` и индексы с проверкой через `EXPLAIN QUERY PLAN`.

SQLite сама следит за типами и ограничениями (`NOT NULL`, `UNIQUE`, `FOREIGN KEY`), умеет эффективно искать по индексам и гарантирует атомарность изменений благодаря транзакциям. Главные сложности — аккуратно настроить внешние ключи (`PRAGMA foreign_keys = ON`), продумать порядок запросов (UPDATE и DELETE меняют данные для последующих выборок) и корректно отображать кириллицу в консоли Windows (решено настройкой UTF-8 и сохранением вывода в файл). Полученные навыки станут основой для подключения БД к серверу в лабораторной работе №5.

## 7. Список использованных источников

1. Официальный сайт SQLite — https://www.sqlite.org/
2. SQLite Tutorial — https://www.sqlitetutorial.net/
3. SQLBolt — интерактивный курс SQL — https://sqlbolt.com/
4. Документация Python `sqlite3` — https://docs.python.org/3/library/sqlite3.html
5. Документация SQLite: Foreign Keys — https://www.sqlite.org/foreignkeys.html
6. Документация SQLite: EXPLAIN QUERY PLAN — https://www.sqlite.org/eqp.html
7. SQL (MDN) — https://developer.mozilla.org/ru/docs/Glossary/SQL
8. DB Browser for SQLite — https://sqlitebrowser.org/
