## Код проекта "Холодильник":

```python
from datetime import datetime, date, timedelta
from decimal import Decimal

DATE_FORMAT = '%Y-%m-%d'


def add(items, title, amount, expiration_date=None):
    if expiration_date is None:
        exp_date = None
    else:
        exp_date = datetime.strptime(expiration_date, DATE_FORMAT).date()

    batch = {'amount': Decimal(str(amount)), 'expiration_date': exp_date}

    if title in items:
        items[title].append(batch)
    else:
        items[title] = [batch]


def add_by_note(items, note):
    parts = note.split()
    if len(parts[-1].split('-')) == 3:
        exp_date = parts[-1]
        amount = Decimal(parts[-2])
        title = ' '.join(parts[:-2])
    else:
        exp_date = None
        amount = Decimal(parts[-1])
        title = ' '.join(parts[:-1])

    add(items, title, amount, exp_date)


def find(items, needle):
    needle_lower = needle.lower()
    return [title for title in items if needle_lower in title.lower()]


def get_amount(items, needle):
    total = Decimal('0')
    for title in find(items, needle):
        for batch in items[title]:
            total += batch['amount']
    return total


def get_expired(items, in_advance_days=None):
    today = date.today()
    if in_advance_days is None:
        check_date = today
    else:
        check_date = today + timedelta(days=in_advance_days)

    expired = []
    for title, batches in items.items():
        total_amount = Decimal('0')
        has_expired = False
        for batch in batches:
            exp = batch['expiration_date']
            if exp is not None and exp <= check_date:
                total_amount += batch['amount']
                has_expired = True
        if has_expired:
            expired.append((title, total_amount))

    return expired
```

---

## Пояснения к коду:

#### Импорты и константы

```python
from datetime import datetime, date, timedelta
from decimal import Decimal

DATE_FORMAT = '%Y-%m-%d'
```

- `datetime` — для парсинга строки с датой (`strptime`) и получения текущей даты/времени.
- `date` — тип даты (без времени), используем для хранения срока годности.
- `timedelta` — для прибавления дней к дате (`today + timedelta(days=...)`).
- `Decimal` — точный тип для количеств, чтобы не было погрешностей float (`0.1 + 0.2 != 0.3` в float).
- `DATE_FORMAT` — единый формат даты `ГГГГ-ММ-ДД`, чтобы не дублировать строку в разных местах.

#### `add(items, title, amount, expiration_date=None)`

```python
def add(items, title, amount, expiration_date=None):
    if expiration_date is None:
        exp_date = None
    else:
        exp_date = datetime.strptime(expiration_date, DATE_FORMAT).date()
```

- Если дата не передана — срок годности `None` (продукт без срока).
- Если передана строка — парсим её в объект `date` через `strptime` и `.date()`. Это нужно, чтобы сравнивать даты между собой (`exp <= check_date`).

```python
    batch = {'amount': Decimal(str(amount)), 'expiration_date': exp_date}
```

- Создаём словарь одной партии: количество и срок годности.
- `Decimal(str(amount))` — приводим к `Decimal` через строку, чтобы не тянуть float-погрешность (если `amount` уже float/Decimal).

```python
    if title in items:
        items[title].append(batch)
    else:
        items[title] = [batch]
```

- Если продукт уже есть в словаре — добавляем новую партию в список.
- Если нет — создаём новый список с одной партией.
- Так один продукт может иметь несколько партий с разными сроками.

#### `add_by_note(items, note)`

```python
def add_by_note(items, note):
    parts = note.split()
```

- Разбиваем строку по пробелам: `"Яйца 5 2026-12-25"` → `['Яйца', '5', '2026-12-25']`.
- Название может состоять из нескольких слов (`"Фабрика №2: яйца 5 2026-12-25"`), поэтому нельзя просто брать `parts[0]`.

```python
    if len(parts[-1].split('-')) == 3:
        exp_date = parts[-1]
        amount = Decimal(parts[-2])
        title = ' '.join(parts[:-2])
    else:
        exp_date = None
        amount = Decimal(parts[-1])
        title = ' '.join(parts[:-1])
```

- Проверяем, похож ли последний элемент на дату: `2026-12-25` при `.split('-')` даёт 3 части. Если да — это дата.
- Тогда количество — предпоследний элемент (`parts[-2]`), а название — всё, что до него (`parts[:-2]`), склеенное пробелами.
- Если последний элемент не дата — количество берём из последнего (`parts[-1]`), срок `None`, название — всё до него.
- `Decimal(parts[-2])` — количество приводим к `Decimal` для точности.

```python
    add(items, title, amount, exp_date)
```

- Вызываем `add`, чтобы не дублировать логику создания партии.

#### `find(items, needle)`

```python
def find(items, needle):
    needle_lower = needle.lower()
    return [title for title in items if needle_lower in title.lower()]
```

- Ищем подстроку без учёта регистра.
- `needle.lower()` — приводим искомое к нижнему регистру один раз.
- В comprehension проверяем `needle_lower in title.lower()` — если подстрока есть в названии, добавляем название в результат.
- Возвращаем список подходящих названий продуктов.

#### `get_amount(items, needle)`

```python
def get_amount(items, needle):
    total = Decimal('0')
    for title in find(items, needle):
        for batch in items[title]:
            total += batch['amount']
    return total
```

- Находим все продукты, подходящие под `needle`, через `find`.
- Для каждого продукта проходим по всем его партиям и суммируем `amount`.
- `Decimal('0')` — стартовое значение типа `Decimal`, чтобы сложение было точным.
- Возвращаем общее количество.

#### `get_expired(items, in_advance_days=None)`

```python
def get_expired(items, in_advance_days=None):
    today = date.today()
    if in_advance_days is None:
        check_date = today
    else:
        check_date = today + timedelta(days=in_advance_days)
```

- `today` — текущая дата.
- Если `in_advance_days` не передан — проверяем только то, что уже истекло или истекает сегодня.
- Если передан — прибавляем дни к сегодняшней дате, получаем «границу» проверки.

```python
    expired = []
    for title, batches in items.items():
        total_amount = Decimal('0')
        has_expired = False
        for batch in batches:
            exp = batch['expiration_date']
            if exp is not None and exp <= check_date:
                total_amount += batch['amount']
                has_expired = True
        if has_expired:
            expired.append((title, total_amount))
```

- Для каждого продукта обнуляем сумму просроченного и флаг.
- Проходим по партиям: если срок есть и он `<= check_date` — добавляем количество в сумму и ставим флаг.
- Если у продукта была хотя бы одна просроченная партия — добавляем **один** кортеж `(название, суммарное количество)` в результат.
- Так несколько просроченных партий одного продукта суммируются в один кортеж, а не дублируются.

```python
    return expired
```

- Возвращаем список кортежей вида `(название, Decimal)`.