# SWAPI Asyncio

Асинхронная загрузка персонажей Star Wars из [SWAPI](https://swapi-node.vercel.app/api/people/) в PostgreSQL.

## Стек

Python 3.10+, asyncio, aiohttp, SQLAlchemy (async), asyncpg, PostgreSQL 16, Docker Compose.

## Структура

- `docker-compose.yml`: контейнер с PostgreSQL
- `models.py`: модель таблицы `people`
- `migrate.py`: создание таблицы
- `load_data.py`: загрузка и сохранение данных

## Запуск

1. Запустить базу:

   ```bash
   docker compose up -d
   ```

2. Создать виртуальное окружение и установить зависимости:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate        # Linux/macOS: source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Создать таблицу:

   ```bash
   python migrate.py
   ```

4. Загрузить данные:

   ```bash
   python load_data.py
   ```

## Проверка

```bash
docker compose exec db psql -U swapi_user -d swapi -c "SELECT count(*) FROM people;"
```

Ожидаемый результат: 82.

## Как это работает

- Страницы списка персонажей запрашиваются параллельно через `asyncio.gather`.
- Пути `homeworld`, `films`, `starships`, `vehicles` заменяются названиями.
- Перед вставкой таблица очищается в той же транзакции, поэтому скрипт можно запускать повторно.

> Порт 5432 должен быть свободен. Если на компьютере запущен локальный PostgreSQL, остановите его или измените порт в `docker-compose.yml` и `migrate.py`.