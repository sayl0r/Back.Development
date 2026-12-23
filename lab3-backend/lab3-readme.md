# Лабораторная работа №3: Маршрутизация, параметры пути и query-параметры

**Студент:** Слукин Юрий Алексеевич
**Группа:** ПИЖ-6-о-25-2
**Технология:** Python + Flask
**Вариант:** 12 (Игры)

## Содержание
- [Лабораторная работа №3: Маршрутизация, параметры пути и query-параметры](#лабораторная-работа-3-маршрутизация-параметры-пути-и-query-параметры)
  - [Содержание](#содержание)
  - [Цель работы](#цель-работы)
  - [Теоретическое обоснование](#теоретическое-обоснование)
  - [Постановка задачи (Вариант 12)](#постановка-задачи-вариант-12)
  - [Листинг программы](#листинг-программы)
  - [Результаты проверки](#результаты-проверки)
  - [Контрольные вопросы](#контрольные-вопросы)
    - [Базовый уровень](#базовый-уровень)
    - [Средний уровень](#средний-уровень)
    - [Продвинутый уровень](#продвинутый-уровень)
  - [Вывод](#вывод)

## Цель работы

Освоить различные способы передачи данных через URL. Научиться строить гибкие маршруты с параметрами пути и query-параметрами, комбинировать их, обрабатывать вложенные ресурсы и валидировать входные данные. Понять разницу между `req.params`, `req.query` и `req.body`.

## Теоретическое обоснование

**Маршрутизация** — механизм сопоставления HTTP-запроса (метод + URL) с кодом-обработчиком.

**Три источника данных в запросе:**
*   **Параметры пути** (`req.params` в Express / аргументы функции во Flask) — часть URL (например, `/games/42`). Используются для идентификации ресурса.
*   **Query-параметры** (`req.query` / `request.args`) — пары «ключ=значение» после `?` (например, `/games?search=Elden`). Используются для фильтрации, сортировки, пагинации.
*   **Тело запроса** (`req.body` / `request.json`) — передается отдельно в POST/PUT/PATCH.

**Валидация параметров** — обязательный этап, так как все параметры из URL приходят как строки. Необходимо проверять типы (число/строка), диапазоны, допустимые значения (белый список).

## Постановка задачи (Вариант 12)

Реализовать REST-подобное API для сущности **«Игры» (games)**:
1.  `GET /games` — все игры.
2.  `GET /games/:id` — одна игра (400 при нечисловом ID, 404 при отсутствии).
3.  `GET /games/:id/reviews` — вложенный ресурс (отзывы).
4.  `GET /platforms/:platform/games` — игры по платформе.
5.  `GET /games/search?search=&sort=&order=&page=&limit=` — поиск, сортировка, пагинация.
6.  `GET /games/:id/details` — детальная информация.
7.  `GET /platforms/:platform/games/:gameId` — игра на платформе.
8.  Обработка 404 для несуществующих маршрутов.

## Листинг программы

```python
from flask import Flask, jsonify, request
import time

app = Flask(__name__)
app.json.ensure_ascii = False

games = [
    {"id": 1, "title": "The Witcher 3", "genre": "RPG", "platform": "PC", "rating": 9.8, "year": 2015},
    {"id": 2, "title": "God of War", "genre": "Action", "platform": "PS5", "rating": 9.5, "year": 2018},
    {"id": 3, "title": "Cyberpunk 2077", "genre": "RPG", "platform": "PC", "rating": 8.5, "year": 2020},
    {"id": 4, "title": "Spider-Man 2", "genre": "Action", "platform": "PS5", "rating": 9.0, "year": 2023},
    {"id": 5, "title": "Elden Ring", "genre": "Souls-like", "platform": "PC", "rating": 9.9, "year": 2022}
]

reviews = {
    1: [
        {"id": 1, "author": "Иван", "text": "Шедевр!", "rating": 10},
        {"id": 2, "author": "Мария", "text": "Лучшая RPG", "rating": 9}
    ],
    2: [
        {"id": 1, "author": "Петр", "text": "Эпично", "rating": 9}
    ]
}

@app.before_request
def log_request():
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {request.method} {request.path}")

# 1. GET /games - все игры
@app.route('/games')
def get_games():
    return jsonify({"count": len(games), "games": games})

# 2. GET /games/:id - одна игра
@app.route('/games/<int:game_id>')
def get_game(game_id):
    game = next((g for g in games if g["id"] == game_id), None)
    if not game:
        return jsonify({"error": "Игра не найдена"}), 404
    return jsonify(game)

# 3. GET /games/:id/reviews - вложенный ресурс (отзывы)
@app.route('/games/<int:game_id>/reviews')
def get_reviews(game_id):
    game = next((g for g in games if g["id"] == game_id), None)
    if not game:
        return jsonify({"error": "Игра не найдена"}), 404
    return jsonify({
        "game": game["title"],
        "count": len(reviews.get(game_id, [])),
        "reviews": reviews.get(game_id, [])
    })

# 4. GET /platforms/:platform/games - игры по платформе
@app.route('/platforms/<string:platform>/games')
def get_games_by_platform(platform):
    filtered = [g for g in games if g["platform"].lower() == platform.lower()]
    return jsonify({
        "platform": platform,
        "count": len(filtered),
        "games": filtered
    })

# 5. GET /games?search=&genre=&platform=&sort=&order=&page=&limit=
@app.route('/games/search')
def search_games():
    result = list(games)

    search = request.args.get('search')
    if search:
        result = [g for g in result if search.lower() in g["title"].lower()]

    genre = request.args.get('genre')
    if genre:
        result = [g for g in result if g["genre"].lower() == genre.lower()]

    platform = request.args.get('platform')
    if platform:
        result = [g for g in result if g["platform"].lower() == platform.lower()]

    sort = request.args.get('sort')
    order = request.args.get('order', 'asc')

    if sort:
        allowed = ['id', 'title', 'rating', 'year']
        if sort not in allowed:
            return jsonify({"error": f"sort должен быть одним из: {allowed}"}), 400
        if order not in ['asc', 'desc']:
            return jsonify({"error": "order должен быть asc или desc"}), 400
        result.sort(key=lambda x: x[sort], reverse=(order == 'desc'))

    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)

    if page < 1:
        return jsonify({"error": "page должен быть >= 1"}), 400
    if limit < 1 or limit > 100:
        return jsonify({"error": "limit должен быть от 1 до 100"}), 400

    start = (page - 1) * limit
    paginated = result[start:start + limit]

    return jsonify({
        "count": len(result),
        "page": page,
        "limit": limit,
        "totalPages": (len(result) + limit - 1) // limit,
        "games": paginated
    })

# 6. GET /games/:id/details - детальная информация
@app.route('/games/<int:game_id>/details')
def get_game_details(game_id):
    game = next((g for g in games if g["id"] == game_id), None)
    if not game:
        return jsonify({"error": "Игра не найдена"}), 404

    return jsonify({
        "game": game,
        "reviews": reviews.get(game_id, []),
        "tags": ["rpg", "action", "open-world"]
    })

# 7. GET /platforms/:platform/games/:gameId - игра на платформе
@app.route('/platforms/<string:platform>/games/<int:game_id>')
def get_platform_game(platform, game_id):
    game = next((g for g in games if g["id"] == game_id and g["platform"].lower() == platform.lower()), None)
    if not game:
        return jsonify({"error": f"Игра с ID={game_id} не найдена на платформе {platform}"}), 404
    return jsonify({"platform": platform, "game": game})

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Маршрут не найден"}), 404

if __name__ == '__main__':
    app.run(port=3000, debug=True)

```

## Результаты проверки

| № | Запрос | Ожидаемый результат |
| :--- | :--- | :--- |
| 1 | `GET /games` | Все игры |
| 2 | `GET /games/1` | The Witcher 3 |
| 3 | `GET /games/999` | 404 Not Found |
| 4 | `GET /games/abc` | 404 (Flask не преобразует в int) / 400 |
| 5 | `GET /games/1/reviews` | Отзывы игры |
| 6 | `GET /platforms/PC/games` | Игры на PC |
| 7 | `GET /games/search?search=Elden` | Поиск |
| 8 | `GET /games/search?sort=rating&order=desc` | Сортировка |
| 9 | `GET /games/search?page=1&limit=2` | Пагинация |
| 10 | `GET /games/1/details` | Детали с отзывами |
| 11 | `GET /platforms/PC/games/1` | Игра на платформе |
| 12 | `GET /anything-else` | 404 |

<details>
<summary><b><code>Tests1</code></b></summary>

![Tests1](screenshots/Screenshot_1.png)

</details>

<details>
<summary><b><code>Tests2</code></b></summary>

![Tests2](screenshots/Screenshot_2.png)

</details>

## Контрольные вопросы

### Базовый уровень

1. **Что такое маршрутизация? Как она работает в Express/Flask?**
   Маршрутизация — это механизм сопоставления HTTP-запроса (метод + URL) с функцией-обработчиком. В Express маршруты объявляются через `app.METHOD(PATH, HANDLER)`, во Flask — через декоратор `@app.route('/path', methods=['GET'])`.

2. **Чем отличаются `req.params`, `req.query` и `req.body`?**
   - `req.params` — параметры пути (часть URL, например `/games/42`), используются для идентификации ресурса.
   - `req.query` — query-параметры после `?` (например, `/games?search=Elden`), используются для фильтрации, сортировки, пагинации.
   - `req.body` — тело запроса (для POST/PUT/PATCH), содержит передаваемые данные.

3. **Как получить параметр пути в Express? Во Flask?**
   - Express: `app.get('/games/:id', (req, res) => { const id = req.params.id; })`.
   - Flask: `@app.route('/games/<int:game_id>') def get_game(game_id): ...`.

4. **Что произойдёт, если не преобразовать параметр пути в число?**
   Параметр придёт как строка. Сравнение `game.id === req.params.id` не сработает (строка ≠ число), поиск вернёт `undefined`/`None`, и вы получите 404 вместо корректного ответа. Нужно явно приводить через `parseInt()` / `int()`.

5. **Как обработать ситуацию, когда параметр пути отсутствует?**
   Если маршрут объявлен с параметром (`/games/:id`), но клиент не передал его — запрос не совпадёт с маршрутом и попадёт в обработчик 404. Если параметр необязательный — объявить его как опциональный (`/games/:id?`) или задать значение по умолчанию.

6. **Что такое вложенные маршруты? Приведите пример.**
   Маршруты, отражающие иерархию ресурсов. Пример: `/games/:id/reviews` — отзывы конкретной игры; `/platforms/:platform/games` — игры определённой платформы.

7. **Какой код ответа возвращается, если ресурс не найден?**
   404 Not Found.

8. **Какой код ответа возвращается при невалидном параметре?**
   400 Bad Request.

9. **Как объявить необязательный параметр пути в Express?**
   В Express 4.x+: `/users/:id?` — знак `?` после имени параметра делает его необязательным. Во Flask — через `defaults` или несколько маршрутов.

10. **Как работает порядок объявления маршрутов в Express? Почему он важен?**
    Express проверяет маршруты в порядке объявления. Более специфичные маршруты должны идти раньше общих. Например, `/games/stats` нужно объявить **до** `/games/:id`, иначе `stats` будет воспринят как `:id` и вернётся 404.


### Средний уровень

11. **Как получить query-параметры в Express/Flask? Чем они отличаются от параметров пути?**
    - Express: `req.query.search`, `req.query.page`.
    - Flask: `request.args.get('search')`.
    Query-параметры идут после `?` и используются для фильтрации/сортировки/пагинации, а параметры пути — часть URL и идентифицируют ресурс.

12. **Как задать значение по умолчанию для query-параметра?**
    - Express: `const page = parseInt(req.query.page) || 1;`
    - Flask: `page = request.args.get('page', 1, type=int)`.

13. **Как реализовать поиск по подстроке через query-параметр?**
    Отфильтровать коллекцию: `result.filter(item => item.name.toLowerCase().includes(search.toLowerCase()))`.

14. **Как реализовать сортировку по нескольким полям?**
    Сортировать последовательно: сначала по одному полю, затем по другому (или использовать компаратор, сравнивающий несколько полей). Например: `sort((a, b) => a.year - b.year || a.title.localeCompare(b.title))`.

15. **Как реализовать пагинацию с подсчётом общего количества страниц?**
    ```js
    const page = parseInt(req.query.page) || 1;
    const limit = parseInt(req.query.limit) || 10;
    const start = (page - 1) * limit;
    const paginated = result.slice(start, start + limit);
    const totalPages = Math.ceil(result.length / limit);
    ```

16. **Как валидировать query-параметры? Какие коды ответов использовать?**
    Проверять типы (число/строка), диапазоны, допустимые значения (белый список). При ошибке — `400 Bad Request`.

17. **Как реализовать фильтрацию по нескольким полям одновременно?**
    Применять фильтры последовательно: `result = result.filter(...)` для каждого поля.

18. **Что произойдёт, если query-параметр передан несколько раз (`?tag=js&tag=node`)?**
    - Express: `req.query.tag` станет массивом `['js', 'node']`.
    - Flask: `request.args.getlist('tag')` вернёт список.

19. **Как ограничить максимальное значение `limit`?**
    Проверка: `if (limit > 100) return res.status(400).json({ error: 'limit max 100' });`.

20. **Как использовать белый список полей для сортировки?**
    Объявить массив допустимых полей и проверять `if (!allowed.includes(sort)) return 400`.

### Продвинутый уровень

20. **Как комбинировать параметры пути и query-параметры в одном запросе?**
    Например: `GET /games/1/reviews?sort=rating&order=desc`. В обработчике использовать и `req.params.id`, и `req.query.sort`.

21. **Как реализовать вложенные маршруты с несколькими уровнями?**
    `/platforms/:platform/games/:gameId/reviews` — три уровня вложенности. В Express: `app.get('/platforms/:platform/games/:gameId/reviews', ...)`.

22. **Как обработать wildcard-маршрут и почему он должен быть последним?**
    Wildcard (`app.use((req, res) => res.status(404)...)`) перехватывает все необработанные запросы. Он должен быть объявлен **после** всех остальных маршрутов, иначе будет перехватывать их.

23. **Как реализовать глобальный обработчик ошибок?**
    - Express: `app.use((err, req, res, next) => { res.status(500).json({ error: err.message }); })`.
    - Flask: `@app.errorhandler(Exception)`.

24. **Как логировать все запросы с IP-адресом клиента?**
    Middleware: `app.use((req, res, next) => { console.log(req.ip, req.method, req.url); next(); })`. Во Flask — `@app.before_request` с `request.remote_addr`.

25. **Как защитить API от слишком больших значений `limit`?**
    Ограничить максимум (например, `limit <= 100`), вернуть `400` при превышении.

26. **Как реализовать статистику по коллекции?**
    Отдельный эндпоинт (например, `/games/stats`), который считает количество, среднее, сумму и т.д. по коллекции.

27. **Как организовать структуру проекта при росте числа маршрутов?**
    Разделить маршруты по файлам/модулям (роутерам), вынести логику в контроллеры, использовать `include`/`Blueprint`.

28. **Как документировать параметры маршрутов (OpenAPI/Swagger)?**
    Описать эндпоинты, параметры, типы, коды ответов в YAML/JSON-спецификации OpenAPI. Подключить Swagger UI (например, `swagger-ui-express`).

29. **Как тестировать маршруты с параметрами в Postman?**
    Создать коллекцию, добавить запросы с разными URL (включая параметры пути и query), настроить тесты во вкладке `Tests` (проверка статуса, полей ответа), запустить `Collection Runner`.

## Вывод

В ходе работы были изучены механизмы маршрутизации в Flask. Реализовано API для сущности «Игры» с параметрами пути, query-параметрами (поиск, сортировка, пагинация), вложенными маршрутами и обработкой ошибок. Освоена валидация входных данных и обработка 404.