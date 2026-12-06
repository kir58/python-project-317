# Анализатор страниц на FastAPI

[![hexlet-check](https://github.com/kir58/python-project-317/actions/workflows/hexlet-check.yml/badge.svg)](https://github.com/kir58/python-project-317/actions)

Создадите полноценное веб-приложение, которое выполняет запросы по сети и сохраняет данные в базу. Настроите CI и выполните деплой.

Учебный проект Хекслета: https://ru.hexlet.io/programs/python
Как это должно работать: https://files.hexlet.app/a/vfyo3a

## Стек

- Python

## Установка

```bash
git clone https://github.com/kir58/python-project-317.git
cd python-project-317
uv sync
make styles
make migrate
uv run pytest
```

## Использование

```bash
DATABASE_URL=postgresql://user:password@localhost:5432/page_analyzer
# user, password и page_analyzer нужно заменить своими значениями

uv run fastapi dev
uv run ruff check .
uv run python -m pytest
```

`make setup` устанавливает зависимости и собирает CSS. Отдельный workflow CI запускает `make setup`, `make lint` и `make test` при пушах и в pull request.

Для сборки Tailwind CSS и плагина `@tailwindcss/forms` нужен Node.js 20 или новее с npm. После изменения шаблонов или исходного CSS выполни `npm run build:css`. Готовый файл доступен по адресу `/static/app.css`.

## Деплой на Render
[Сайт](https://python-project-317.onrender.com/)
Создайте Web Service из этого репозитория и выберите Docker. Оставьте поля команд сборки и запуска пустыми. В `Dockerfile` уже указаны `make build` для сборки и `make render-start` для запуска контейнера. В настройках сервиса добавьте переменную `SECRET_KEY` со случайным значением. Приложение использует порт из переменной `PORT`.

---

<details>
<summary>Автоматические тесты Хекслета</summary>

Тесты запускаются на каждый коммит. За запуск отвечает файл `.github/workflows/hexlet-check.yml` — не удаляйте и не переименовывайте ни его, ни репозиторий.

</details>

## О Хекслете

[Хекслет](https://ru.hexlet.io/) — школа программирования: авторские программы обучения с практикой, поддержкой наставников и реальными проектами, которые остаются в резюме. Этот репозиторий — один из таких проектов.

