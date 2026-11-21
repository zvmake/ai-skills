# Матрица инструментов и конструкций аудита по технологическим стекам

Используется на Шаге 2 (определение стека по корневым манифестам) и субагентами на Шагах 3–4 для работы с конфигурациями покрытия, провайдерами измерения, поиском прагм подавления и проверкой границ слоёв в конкретной экосистеме проекта.

---

## 1. Измерение покрытия, явный знаменатель и прагмы подавления (`ignore` census)

| Экосистема | Типовой раннер и инструмент покрытия | Как задаётся полный продуктовый знаменатель и ветви (`branches`) | Типовые ловушки провайдера и артефактов компиляции | Паттерны для сплошного `grep`-поиска прагм подавления покрытия в коде |
|---|---|---|---|---|
| **JavaScript / TypeScript** | `Jest`, `Vitest`, `Node test runner`, `c8` / `nyc` | Явный `collectCoverageFrom` / `coverage.include` + `all: true`; запрет скрытого `coveragePathIgnorePatterns`; 4 метрики (`statements`, `branches`, `functions`, `lines`); исключение `*.spec.*`/`*.test.*` | При `emitDecoratorMetadata` фантомные ветви `design:paramtypes` лечатся явным `coverageProvider: 'v8'` (а для TS/UI без метаданных — `'babel'`/istanbul), а не исключением файлов; в `Node --experimental-test-coverage` неимпортированные файлы выпадают без явного подключения | `istanbul ignore`, `v8 ignore`, `c8 ignore`, `node:coverage disable`, `node:coverage ignore` |
| **Python** | `pytest` + `coverage.py` (`pytest-cov`) | `[tool.coverage.run] source = ["<pkg>"]` и `branch = true` (либо `--cov=<pkg> --cov-branch`); `omit` содержит только тесты, миграции и точку старта, **не** исключая `schemas/`/`dto/` с валидаторами `Pydantic` | Без `source = [...]` неимпортированные модули (воркеры, CLI) полностью выпадают из отчёта; при `branch = false` скрываются половины условий `if/else`; с Python 3.12+ учитывать режим `sys.monitoring` vs C-tracer при пере-базировании | `pragma:\s*no\s*cover`, `pragma:\s*no\s*branch` |
| **Go** | `go test -cover` | Обязательно `-coverpkg=./...` (иначе покрытие считается только внутри пакета своего теста, а вызовы соседних пакетов игнорируются); сгенерированные `*.pb.go` / `mock_*.go` фильтруются закрытым списком из `cover.out` | Стандартный `go test -cover` считает блоки операторов (`statements`), а не булевы подвыражения внутри одного `if`; `-covermode=atomic` обязателен при тестах с `-race` и горутинами | Штатной встроенной прагмы нет — ищи кастомные фильтры `cover.out` в скриптах CI и комментарии `coverage:ignore` / `nocover` |
| **Java / Kotlin** | `JUnit 5` + `JaCoCo` / `Kover` | `JaCoCo` `check` с правилами `INSTRUCTION` и `BRANCH` (и точным бюджетом `MISSEDCOUNT` для документированного недостижимого кода); исключаются только сгенерированные классы, `Application.main` и конфигурационные бины без логики | В `Kotlin` компилятор генерирует синтетические байткод-ветви для `data class`, `coroutines` и `null`-проверок — для `Kotlin` предпочтителен `Kover` или актуальный `JaCoCo` с фильтрами компиляторных артефактов вместо исключения доменных классов | `@Generated`, `@ExcludeFromJacocoGeneratedReport`, `// coverage:ignore` |
| **.NET (C#)** | `xUnit` / `NUnit` + `Coverlet` | `Include` по продуктовым сборкам, `ExcludeByFile` только для миграций EF и автогенерации (`*.g.cs`), контроль `line` и `branch` (`ThresholdType = line,branch`) | Async state-machine и автосвойства при неверной конфигурации инструментатора дают фантомные ветви — лечится настройкой `Coverlet` (`ExcludeByAttribute` для компиляторного `CompilerGenerated`), а не исключением сервисов | `ExcludeFromCodeCoverage` |
| **Rust** | `cargo-llvm-cov` / `tarpaulin` | `cargo llvm-cov --workspace --all-targets` с `--ignore-filename-regex` только для тестов/бенчмарков/сгенерированного кода; экспорт `--json` и проверка `--fail-under-lines` / `--fail-under-regions` | Макросы (`derive`, процедурные макросы) и ветки паник могут создавать синтетические регионы — сверяй по отчёту регионов, не исключая модули целиком | `coverage\(off\)`, `tarpaulin::skip`, `LCOV_EXCL_` |
| **PHP** | `PHPUnit` + `PCOV` / `Xdebug` | Секция `<source><include>` в `phpunit.xml` на весь каталог `src/`/`app/` без исключения `Requests`/`DTO` с правилами валидации | `PCOV` считает строки, а для полного анализа ветвей и путей (`branch`/`path`) в `PHPUnit` требуется режим `Xdebug` — смена драйвера является `rebaseline` | `@codeCoverageIgnore`, `@codeCoverageIgnoreStart` |
| **Ruby** | `RSpec` / `Minitest` + `SimpleCov` | `SimpleCov.start` в самом верху `spec_helper.rb` **до** загрузки файлов приложения + `track_files '{app,lib}/**/*.rb'` и `enable_coverage :branch` | Если `track_files` не задан, не загруженные тестами классы и воркеры полностью отсутствуют в знаменателе | `#\s*:nocov:` |

**Паттерны поиска отключённых и сфокусированных тестов (`skip` / `only` census на Шаге 4):**
- `JS/TS`: `\.(skip|only|todo)\b`, `\b(xit|xdescribe|fit|fdescribe)\b`, `test\.fixme\b`
- `Python`: `pytest\.mark\.(skip|skipif|xfail)`, `@unittest\.skip`
- `Go` / `JVM` / `.NET` / `Rust` / `PHP` / `Ruby`: `t\.Skip`, `@Disabled`, `@Ignore`, `Skip\s*=`, `#\[ignore`, `markTestSkipped`, `\bxit\b|\bxcontext\b`

---

## 2. Подавления анализаторов, обходы типов и контроль границ слоёв

| Экосистема | Маркеры подавления типов и линтеров (технический долг, ось 5.1) | Инструменты автоматического контроля границ модулей и слоёв (ось 3.1) | Безопасные `read-only` статпроверки (однократно в потоке замеров на Шаге 4) |
|---|---|---|---|
| **JS / TS** | `as any`, `: any`, `@ts-ignore`, `@ts-expect-error`, `@ts-nocheck`, `eslint-disable` | `@nx/enforce-module-boundaries`, `eslint-plugin-boundaries`, `dependency-cruiser`, `import/no-cycle` | `tsc --noEmit`, `eslint`, `npm audit --omit=dev` (или штатный скрипт аудита проекта) |
| **Python** | `# type: ignore`, `typing.Any`, `# noqa`, `# pylint: disable` | `import-linter`, `tach`, `ruff` правила импортов | `mypy` / `pyright`, `ruff check`, `pip-audit` |
| **Go** | `//nolint`, `interface{}` / `any` без необходимости, `unsafe.Pointer` | Встроенная изоляция `internal/`, `depguard` (`golangci-lint`), запрет циклов компилятором | `go vet ./...`, `golangci-lint run`, `govulncheck ./...` |
| **Java / Kotlin** | `@SuppressWarnings`, `@Suppress`, сырые generic-типы | `ArchUnit`, модули `Maven`/`Gradle`, `Java Platform Module System` | `mvn test-compile` / `gradle check -x test`, `SpotBugs` / `detekt` |
| **.NET (C#)** | `#pragma warning disable`, `[SuppressMessage]`, `dynamic`, `!` (`null-forgiving`) | `NetArchTest`, `ArchUnitNET`, разделение `.csproj` без обратных `ProjectReference` | `dotnet build --no-Incremental`, `dotnet list package --vulnerable` |
| **Rust** | `#[allow(...)]`, `unsafe { ... }`, `.unwrap()` / `.expect(...)` в продуктовых обработчиках | Границы crate в workspace `Cargo.toml`, видимость `pub(crate)` / `pub(super)` | `cargo check --workspace`, `cargo clippy --workspace`, `cargo audit` |
| **PHP** | `@phpstan-ignore`, `@psalm-suppress`, `@` (оператор подавления ошибок) | `Deptrac`, `PHPStan` / `Psalm` правила архитектуры | `phpstan analyse`, `composer audit` |
| **Ruby** | `# rubocop:disable`, `send(...)` к приватным методам чужих объектов | `Packwerk`, `rubocop` правила зависимостей | `bundle exec rubocop`, `bundle audit` |
