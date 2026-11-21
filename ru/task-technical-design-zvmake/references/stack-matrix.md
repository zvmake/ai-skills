# Матрица стек-специфичных конструкций для проработки ТЗ и аудита

Справочник для адаптации универсальных шагов `SKILL.md` под конкретный технологический стек проекта. Стек определяется на Шаге 1–2 по манифестам репозитория (`package.json`, `pyproject.toml` / `requirements.txt`, `pom.xml` / `build.gradle(.kts)`, `*.csproj` / `*.sln`, `go.mod`, `Cargo.toml`, `composer.json`, `Gemfile`) и конфигурациям сборки/CI.

Перечни ниже — ориентиры по экосистемам: всегда сверяйся с теми библиотеками и версиями, которые фактически зафиксированы в манифестах целевого репозитория.

---

## 1. Контракты, типы и схемы валидации (Раздел 5 ТЗ)

В ТЗ приводятся только декларации типов, схем и сигнатур **без реализации тел бизнес-методов**:

| Экосистема | Форма записи контрактов и валидации |
|---|---|
| **JavaScript / TypeScript** | TypeScript `interface` / `type`, сигнатуры функций/методов, схемы `zod` / `valibot` / `yup` / DTO с `class-validator`, JSON Schema / OpenAPI |
| **Python** | сигнатуры с type hints (PEP 484/604), `Pydantic` `BaseModel` / `TypeAdapter`, `TypedDict`, `dataclass(frozen=True)`, `Protocol`, сериализаторы DRF / `marshmallow` |
| **Java / Kotlin** | `interface`, Java `record` / Kotlin `data class` и `sealed interface`, аннотации Jakarta Bean Validation (`@NotNull`, `@Size`, `@Valid`) |
| **.NET (C#)** | `interface`, `record` / `readonly record struct`, сигнатуры с nullable reference types, `FluentValidation` / `DataAnnotations` |
| **Go** | экспортируемые `struct` с тегами сериализации/валидации (`json`, `validate`), минимальные `interface` на стороне потребителя, сигнатуры `func(..., ctx context.Context) (..., error)` |
| **Rust** | `struct` / `enum` с `#[derive(Serialize, Deserialize)]` (`serde`), `trait`, типы `Result<T, DomainError>`, `validator` / `garde` |
| **PHP** | `interface`, `readonly class` / DTO со строгой типизацией (`declare(strict_types=1)`), `enum`, атрибуты Symfony Validator / Form Request |
| **Ruby** | сигнатуры с RBS / Sorbet `sig`, `Data.define` / `Struct`, `dry-schema` / `dry-validation`, Strong Parameters |

---

## 2. Публичные точки экспорта, регистрация модулей и швы (Раздел 4 «Файловый манифест»)

При сборке файлового манифеста и разведке поверхности обязательно проверь, не требует ли изменение контракта или нового сервиса правок в точках связывания:

| Экосистема | Файлы швов, которые часто забывают включить в манифест |
|---|---|
| **JavaScript / TypeScript** | индексные barrel-файлы (`index.ts`), `exports` в `package.json`, DI-модули (`*.module.ts`: `providers`, `exports`, `imports`), роутеры, алиасы `tsconfig*.json` |
| **Python** | `__init__.py` (`__all__`), подключение роутеров (`include_router`, `urlpatterns`), фабрики зависимостей (`Depends`), регистрация задач воркера (`celery_app`, `autodiscover_tasks`), `alembic/env.py` (импорт новых моделей) |
| **Java / Kotlin** | `@Configuration` / `@Bean`, модульные дескрипторы `module-info.java`, `META-INF/services`, регистрация контроллеров/фильтров/конвертеров |
| **.NET (C#)** | расширение регистрации DI (`IServiceCollection`: `AddScoped` / `AddSingleton`), маппинг эндпоинтов в `Program.cs`, `DbContext` (`DbSet<T>`, `OnModelCreating`) |
| **Go** | конструкторы `New*` и сборка графа зависимостей в `cmd/.../main.go` или Wire/Fx-провайдерах, регистрация маршрутов в мультиплексоре/роутере |
| **Rust** | объявления модулей и реэкспорты (`mod`, `pub use`) в `lib.rs` / `mod.rs` / `main.rs`, регистрация роутов/состояния (`Router::new().route(...).with_state(...)`), `Cargo.toml` features |
| **PHP** | ServiceProvider / `services.yaml`, файлы маршрутов (`routes/api.php`, `routes.yaml`), `composer.json` autoload |
| **Ruby** | `config/routes.rb`, initializers, автозагрузка Zeitwerk (соответствие пути файла и модуля) |

---

## 3. Транзакции, конкурентность и блокировки (Раздел 6 «Алгоритм»)

В алгоритме ТЗ явно указывай механизм защиты от гонок (`TOCTOU`, `lost update`, `double spend / double refund`) и вынос сетевого ввода-вывода за пределы транзакции БД:

- **Атомарная мутация в СУБД:** условный `UPDATE ... SET counter = counter - :delta WHERE id = :id AND status = 'ACTIVE' AND counter >= :delta` с проверкой числа затронутых строк (`rowcount == 1`), либо пессимистичная блокировка строки `SELECT ... FOR UPDATE` (`with_for_update()` в SQLAlchemy/Django, `@Lock(PESSIMISTIC_WRITE)` в JPA, `FOR UPDATE` в SQL/QueryBuilder) в строго зафиксированном порядке таблиц (например, всегда `Document → TenantQuota` для исключения взаимных блокировок / deadlocks).
- **Изоляция транзакций от внешней сети:** вызовы объектного хранилища (S3), внешних HTTP/gRPC API, почтовых шлюзов и брокеров сообщений не должны выполняться внутри открытой транзакции БД с удерживаемыми блокировками. Используй паттерны Transactional Outbox, двухфазные статусы (`PENDING_UPLOAD → ACTIVE`, `ACTIVE → PENDING_PURGE`) с идемпотентным фоновым дочистителем и явной компенсацией при сбое.
- **Точные типы для денег, квот и времени:** целочисленные минимальные единицы (`int64` / `BigInt` — копейки, центы, байты) или точные десятичные типы (`Decimal`, `BigDecimal`, `NUMERIC(p, s)`) вместо `float`/`double`; метки времени строго в UTC с учётом точности хранения СУБД.

---

## 4. Тест-план и граница запрета текстовых контент-замков (Раздел 11 ТЗ)

1. **Запрещено (текстовые контент-замки по исполняемому коду и комментариям):**
   - Запрещено проектировать тесты, которые читают исходные файлы продуктового кода или скриптов (`.ts`, `.js`, `.py`, `.java`, `.kt`, `.cs`, `.go`, `.rs`, `.php`, `.rb`, `.sh`) как текст (`readFileSync`, `Path.read_text`, `os.ReadFile` и т.п.) и проверяют наличие строк, регулярных выражений или слов в документирующих комментариях (`JSDoc`, `docstrings`, `Javadoc`, `XML-doc`, `rustdoc`).
   - Любое правило поведения, валидации, транзакционности или DI проверяется **вызовом реального кода/эндпоинта/обработчика** на контролируемых входах и проверкой возвращаемого результата, состояния БД/моков и побочных эффектов.
2. **Допустимое исключение для статических проверок декларативных артефактов:**
   - Статическая проверка структуры допустима только для **неисполняемых конфигурационных, инфраструктурных и схемных файлов** (манифесты зависимостей `package.json` / `pyproject.toml` / `Cargo.toml`, конфигурации сборки и линтеров, файлы схем `*.prisma` / `openapi.yaml` / `*.proto`, SQL-файлы миграций `*.sql`, `.gitattributes`), которые не являются вызываемыми функциями.

---

## 5. Типовые исполняемые команды для Acceptance Criteria (Раздел 13 ТЗ)

Выбирай **штатные команды целевого репозитория** (из `package.json` `scripts`, `Makefile`, CI-пайплайна). Если обёрток нет — используй стандартные команды экосистемы:

| Экосистема | Проверка типов / компиляция | Линтер / форматтер | Запуск целевых тестов |
|---|---|---|---|
| **JS / TS** | `npm run typecheck` / `npx tsc --noEmit` | `npm run lint` | `npx vitest run <path>` / `npx jest <path>` |
| **Python** | `mypy <path>` / `pyright <path>` | `ruff check <path>` | `pytest <path> -q` |
| **Java / Kotlin** | `./gradlew testClasses` / `mvn test-compile` | `./gradlew checkstyleMain detekt` | `./gradlew test --tests "<Pattern>"` |
| **.NET (C#)** | `dotnet build --no-restore` | `dotnet format --verify-no-changes` | `dotnet test --filter "<FullyQualifiedName>"` |
| **Go** | `go build ./...` | `golangci-lint run` / `go vet ./...` | `go test -race ./path/...` |
| **Rust** | `cargo check --all-targets` | `cargo clippy --all-targets -- -D warnings` | `cargo test <test_name>` |
| **PHP** | `vendor/bin/phpstan analyse` | `vendor/bin/phpcs` / `pint --test` | `vendor/bin/phpunit <path>` |
| **Ruby** | `bundle exec srb tc` / `steep check` | `bundle exec rubocop <path>` | `bundle exec rspec <path>` |
