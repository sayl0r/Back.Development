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