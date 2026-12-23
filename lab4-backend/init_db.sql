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
