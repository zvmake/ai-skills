# Agent Skills Repository / Репозиторий навыков для ИИ-агентов

[Русский](#русский) · [English](#english)

---

## Русский

Коллекция навыков (skills) для ИИ-агентов в двух языковых версиях: на русском и на английском языке.

### Структура репозитория

Навыки разделены по языковым каталогам. Внутри каждого из них лежат отдельные папки навыков:

```text
.
├── ru/
│   └── <skill-name>/
│       ├── README.md   # Описание и рекомендации для человека
│       └── SKILL.md    # Инструкция для ИИ-агента
└── en/
    └── <skill-name>/
        ├── README.md   # Human guide and best-use tips
        └── SKILL.md    # Instructions for the AI agent
```

> **Важно:** перед подключением и использованием любого навыка **обязательно прочитайте его собственный `README.md`** (`ru/<skill-name>/README.md`). В нём собрано главное: какие задачи решает навык, что нужно подготовить для запуска (например, переменные окружения или утилиты) и как формулировать запросы, чтобы применять его с максимальной пользой.

### Установка навыка

Выберите нужный язык (`ru` или `en`) и устанавливайте конкретную папку `<skill-name>` — не весь репозиторий целиком, чтобы языковые версии с одинаковыми именами не пересекались.

#### Способ 1. Через `skills` CLI

Укажите прямую ссылку на папку нужного навыка в выбранной локали:

```bash
# Установка в текущий проект
npx skills add https://github.com/<owner>/<repo>/tree/main/ru/<skill-name>

# Глобальная установка (доступен во всех проектах)
npx skills add https://github.com/<owner>/<repo>/tree/main/ru/<skill-name> -g
```

#### Способ 2. Вручную

1. Склонируйте репозиторий или скачайте архив.
2. Скопируйте папку нужного навыка `ru/<skill-name>` в каталог навыков вашего агента:
   - глобально (для всех проектов): `~/.agents/skills/<skill-name>` (или `~/.claude/skills/<skill-name>`);
   - локально в проект: `.agents/skills/<skill-name>` (или `.claude/skills/<skill-name>`).
3. Выполните шаги подготовки из файла `README.md` выбранного навыка.

---

## English

A collection of AI agent skills maintained in two languages: English and Russian.

### Repository Layout

Skills are grouped by language directory, with each skill in its own folder:

```text
.
├── en/
│   └── <skill-name>/
│       ├── README.md   # Human guide and best-use tips
│       └── SKILL.md    # Instructions for the AI agent
└── ru/
    └── <skill-name>/
        ├── README.md   # Описание и рекомендации для человека
        └── SKILL.md    # Инструкция для ИИ-агента
```

> **Important:** before installing or using any skill, **always read that skill's own `README.md`** (`en/<skill-name>/README.md`). It explains what the skill is designed for, any required setup (such as environment variables or runtime tools), and how to use it most effectively.

### Installing a Skill

Pick your preferred language (`en` or `ru`) and install the specific `<skill-name>` folder directly so bilingual versions with identical skill names do not collide.

#### Option 1. Using the `skills` CLI

Pass the direct URL to the skill folder inside the chosen language directory:

```bash
# Install into the current project
npx skills add https://github.com/<owner>/<repo>/tree/main/en/<skill-name>

# Install globally (available across all projects)
npx skills add https://github.com/<owner>/<repo>/tree/main/en/<skill-name> -g
```

#### Option 2. Manual Installation

1. Clone this repository or download it as an archive.
2. Copy the `en/<skill-name>` folder into your agent's skills directory:
   - global (all projects): `~/.agents/skills/<skill-name>` (or `~/.claude/skills/<skill-name>`);
   - project-level: `.agents/skills/<skill-name>` (or `.claude/skills/<skill-name>`).
3. Follow any setup instructions in that skill's `README.md`.
