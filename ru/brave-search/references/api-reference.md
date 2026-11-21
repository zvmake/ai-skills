# Справочник Brave Search API

Дополнение к скиллу `brave-search`. Все данные проверены реальными запросами на рабочем ключе.

## Содержание

- Базовая информация и авторизация
- Эндпоинты (`web/search`, `news/search`, `images/search`, `videos/search`, `llm/context`)
- Ошибки API
- curl-примеры (резерв без Python и Node.js)
- Дополнительно

## Базовая информация

- База: `https://api.search.brave.com/res/v1`
- Авторизация: заголовок `X-Subscription-Token: <ключ>`; ключ передаётся ТОЛЬКО через переменную окружения `BRAVE_API_KEY` (скрипты `scripts/brave_search.py` и `scripts/brave_search.mjs` также поддерживают алиасы `BRAVE_SEARCH_API` и `BRAVE_KEY_API`; никогда не хранить ключ в файлах, коде и логах).
- Заголовки запроса: `Accept: application/json`, `Accept-Encoding: gzip` (ответ приходит в gzip; curl — флаг `--compressed`, Python — распаковка по заголовку `Content-Encoding`).
- Стоимость: ~$5 за 1000 запросов, $5 бесплатных кредитов ежемесячно (тариф Search). Экономь запросы.
- Доступность на текущем ключе (проверено): `web`, `news`, `images`, `videos`, `llm-context` — работают. `suggest/search`, `spellcheck/search`, `chat/completions` (Answers) и summarizer — недоступны (ошибка `OPTION_NOT_IN_PLAN` либо отсутствие данных суммаризации).

## Эндпоинты

### web/search — общий веб-поиск

| Параметр | Значения | Примечание |
|---|---|---|
| `q` | строка | обязательный |
| `count` | 1–20 (по умолчанию 20) | `count=21` → ошибка 422 |
| `offset` | 0–9 | пагинация |
| `country` | `US`, `RU`, … | код страны |
| `search_lang` | `en`, `ru`, … | язык контента |
| `ui_lang` | `en-US`, `ru-RU`, … | язык интерфейса |
| `safesearch` | `off` / `moderate` / `strict` | фильтр контента |
| `freshness` | `pd` / `pw` / `pm` / `py` или диапазон `YYYY-MM-DDtoYYYY-MM-DD` | диапазон проверен: `2026-09-01to2026-10-08` |
| `text_decorations` | `true` / `false` | подсветка `<strong>` в описаниях |
| `spellcheck` | `true` / `false` | автоправка запроса |
| `result_filter` | CSV: `web,news,videos,images,discussions,faq,infobox,locations` | какие секции вернуть |
| `extra_snippets` | `true` / `false` | дополнительные сниппеты |
| `goggles` | URL/имя | кастомный ранкинг |
| `units` | `metric` / `imperial` | единицы измерения |

Ключи ответа: `type`, `query`, `mixed`, `web.results[]`, плюс секции `news`, `videos`, `faq`, `infobox`, `discussions` (набор зависит от запроса).

Поля `web.results[]`: `title`, `url`, `description` (содержит HTML-теги `<strong>`), `age`, `page_age`, `language`, `profile{name,url,long_name,img}`, `meta_url`, `thumbnail`, `extra_snippets`, `subtype`, `family_friendly`.

### news/search — новости

`q`, `count` 1–100 (по умолчанию 20), `offset` 0–9, `country`, `search_lang`, `ui_lang`, `freshness` (`pd`…`py` или диапазон), `safesearch`, `spellcheck`, `extra_snippets`, `goggles`.

Ответ: `type`, `query`, `results[]` (верхний уровень!): `title`, `url`, `description`, `age`, `page_age`, `meta_url`, `thumbnail`, `profile`, `extra_snippets`.

### images/search — изображения

`q`, `count` 1–200 (по умолчанию 50), `country`, `search_lang`, `safesearch` (`off` / `strict`, по умолчанию `strict`), `spellcheck`.

Ответ: `results[]`: `title`, `url` (страница с картинкой), `source`, `page_fetched`, `thumbnail.src`, `properties.url` (прямая ссылка на изображение), `properties.placeholder`, `meta_url`, `confidence`.

### videos/search — видео

`q`, `count` 1–100 (по умолчанию 20), `offset` 0–9, `country`, `search_lang`, `ui_lang`, `freshness`, `safesearch`, `spellcheck`.

Ответ: `results[]`: `title`, `url`, `description`, `age`, `page_age`, `video{duration,views,creator,publisher,requires_subscription,tags,author}`, `meta_url`, `thumbnail`.

### llm/context — контекст для LLM/RAG

Параметры: `q`; `country`; `search_lang`; `count` (1–50, подтверждено: 51 → 422); `freshness`; `maximum_number_of_tokens` (1024–32768); `maximum_number_of_urls` (1–50); `maximum_number_of_snippets` (1–256); `maximum_number_of_tokens_per_url` (512–8192); `maximum_number_of_snippets_per_url` (1–100); `context_threshold_mode` (`disabled`/`strict`/`lenient`/`balanced`); `goggles`; `spellcheck`; `enable_local`; `enable_source_metadata`.

Проверено: `maximum_number_of_urls=3`, `maximum_number_of_snippets=5`, `maximum_number_of_tokens_per_url=1024`, `context_threshold_mode=balanced`, `maximum_number_of_tokens=1024` → HTTP 200.

Ответ: `grounding.generic[]` `{url, title, snippets[]}`, `grounding.map[]`, `sources` `{url: {title, hostname, age[], snippet}}` (age — массив из трёх значений, третье — «N days ago»).

## Ошибки

Формат: `{"type":"ErrorResponse","error":{"id","status","detail","meta","code"},"time"}`

Проверенные случаи:

- 422 `VALIDATION` — например «Count should be less than or equal to 20» (web, `count=21`); в `meta.errors[]` детали по каждому полю
- 422 `SUBSCRIPTION_TOKEN_INVALID` — «The provided subscription token is invalid.» (неверный ключ)
- 400 `OPTION_NOT_IN_PLAN` — «The option is not included in the plan.» (эндпоинт недоступен на тарифе)
- 429 — превышен лимит запросов: снизь темп (не более 1 запроса/сек при залпе) и повтори позже

## curl-примеры (для окружений без Python и Node.js)

bash / zsh:

```bash
export BRAVE_API_KEY="<ключ>"

# web
curl -s --compressed "https://api.search.brave.com/res/v1/web/search?q=python+asyncio&count=5" \
  -H "Accept: application/json" -H "X-Subscription-Token: $BRAVE_API_KEY"

# news на русском (кодирование запроса через -G --data-urlencode)
curl -s --compressed -G "https://api.search.brave.com/res/v1/news/search" \
  --data-urlencode "q=ИИ-агенты" -d "count=5" -d "freshness=pd" -d "country=RU" -d "search_lang=ru" -d "ui_lang=ru-RU" \
  -H "Accept: application/json" -H "X-Subscription-Token: $BRAVE_API_KEY"

# images
curl -s --compressed -G "https://api.search.brave.com/res/v1/images/search" \
  --data-urlencode "q=озеро Байкал" -d "count=3" \
  -H "Accept: application/json" -H "X-Subscription-Token: $BRAVE_API_KEY"

# videos
curl -s --compressed -G "https://api.search.brave.com/res/v1/videos/search" \
  --data-urlencode "q=озеро Байкал" -d "count=2" \
  -H "Accept: application/json" -H "X-Subscription-Token: $BRAVE_API_KEY"

# llm-context
curl -s --compressed -G "https://api.search.brave.com/res/v1/llm/context" \
  --data-urlencode "q=what is asyncio" -d "maximum_number_of_tokens=4096" \
  -H "Accept: application/json" -H "X-Subscription-Token: $BRAVE_API_KEY"
```

PowerShell (важно: `curl.exe` — настоящий curl; `curl` без `.exe` — алиас Invoke-WebRequest с другим синтаксисом):

```powershell
$env:BRAVE_API_KEY = "<ключ>"
curl.exe -s --compressed "https://api.search.brave.com/res/v1/web/search?q=test&count=5" -H "Accept: application/json" -H "X-Subscription-Token: $env:BRAVE_API_KEY"
```

## Дополнительно

- Описания web/news содержат HTML-теги `<strong>` — очищай перед показом пользователю (скрипт скилла делает это автоматически).
- Секции web-ответа можно ограничить через `result_filter`, чтобы не тратить контекст.
- Лимиты подтверждены ответами API (news/videos count=101 → 422 «less than or equal to 100», offset=10 → 422 «less than or equal to 9»); скрипт скилла отклоняет такие значения локально до запроса — кредиты не тратятся.
- Русскоязычная выдача: передавай `country=RU`, `search_lang=ru`, `ui_lang=ru-RU` — иначе результаты и интерфейс будут англоязычными.
- Официальная интерактивная документация: https://api-dashboard.search.brave.com/documentation
- Параметры эндпоинтов из официального репозитория Brave: https://github.com/brave/brave-search-mcp-server
