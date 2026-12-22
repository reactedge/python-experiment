# Python Project --- Engineering Baseline

A repeatable foundation for Python applications using uv, strict type checking, runtime validation and automated testing.

## 1. Toolchain

  Responsibility                      Python     TypeScript equivalent
  ----------------------------------- ---------- -----------------------
  Project and dependency management   uv         npm
  Dependency lockfile                 uv.lock    package-lock.json
  Static type checking                mypy       tsc --noEmit
  Runtime validation                  Pydantic   Zod
  Linting and formatting              Ruff       ESLint / Prettier
  Automated testing                   pytest     Vitest

## 2. Initialise the project

Install uv using the instructions at https://docs.astral.sh/uv/getting-started/installation/.

``` bash
uv init --package my-project
cd my-project
uv python pin 3.13 
uv add --dev mypy ruff pytest pydantic-settings uvicorn opentelemetry-sdk opentelemetry-exporter-otlp opentelemetry-api httpx
uv add pydantic
uv sync
```

Pydantic is useful when processing external data; omit it if the application does not need runtime schema validation. Python 3.13 is an example baseline; select a version supported by your deployment environment and dependencies, and align `requires-python` in `pyproject.toml` with your compatibility policy.

## 3. Project structure

``` text
my-project/
├── src/
│   └── my_project/
│       ├── __init__.py
│       ├── models.py
│       └── json_reader.py
├── tests/
│   └── test_models.py
├── .env.example
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

The generated package exposes a `main()` function through `[project.scripts]` in `pyproject.toml`:

``` toml
[project.scripts]
my-project = "my_project:main"
```

Run the application from the project root:

``` bash
uv run my-project
```

Use relative imports between modules in the same package, for example `from .models import InventoryItem`.

## 4. Dependency management

  ---------------------------------------------------------------------------------------------------------
  Command                 Purpose                                 Composer equivalent
  ----------------------- --------------------------------------- -----------------------------------------
  `uv add pydantic`       Add a runtime dependency                `composer require`

  `uv add --dev mypy`     Add a development dependency            `composer require --dev`

  `uv remove pydantic`    Remove a dependency                     `composer remove`

  `uv lock`               Resolve/update lockfile as needed       No exact equivalent

  `uv lock --check`       Verify lockfile consistency             Partial equivalent: `composer validate`

  `uv sync --locked`      Install without changing the lockfile   `composer install`

  `uv sync --upgrade`     Upgrade and install dependencies        `composer update`

  `uv tree`               Inspect dependency tree                 `composer show --tree`
  ---------------------------------------------------------------------------------------------------------

`uv add` normally updates `pyproject.toml`, `uv.lock` and `.venv`. `uv run` normally checks and synchronises the project before execution. Use `--locked` in CI to prevent implicit lockfile changes.

## 5. Configure strict static typing

Add the following sections to the existing `pyproject.toml` (do not duplicate existing sections):

``` toml
[tool.mypy]
strict = true

[tool.ruff]
line-length = 88

[tool.ruff.lint]
select = ["E4", "E7", "E9", "F", "I"]

[tool.pytest.ini_options]
testpaths = ["tests"]
```

Run static type checking:

``` bash
uv run mypy src tests
```

### Type safety principles

-   Annotate function parameters, return types and class attributes.
-   Use `-> None` for functions that return no value.
-   Prefer inference for straightforward local variables.
-   Use precise collection types such as `list[str]` and `dict[str, int]`.
-   Use `str | None` for nullable values; handle `None` explicitly.
-   Prefer `object` to `Any` for unvalidated external data. `object` is the closest Python equivalent to TypeScript's `unknown`.
-   Avoid unnecessary casts, blanket `# type: ignore` comments and untyped interfaces.
-   Use snake_case for functions and variables, PascalCase for classes.

``` python
def calculate_total(quantities: list[int]) -> int:
    return sum(quantities)
```

Python does not enforce type hints at runtime. Mypy must be run explicitly, preferably as a mandatory CI gate. Strict mode improves coverage but does not eliminate every use of `Any`.

## 6. Validate external data with Pydantic

Keep file access separate from domain validation.

`src/my_project/json_reader.py`:

``` python
import json
from pathlib import Path


def read_json(file: Path) -> object:
    with file.open(encoding="utf-8") as data_file:
        data: object = json.load(data_file)
        return data
```

`src/my_project/models.py`:

``` python
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter


class InventoryItem(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    name: str = Field(min_length=1)
    category: str = Field(min_length=1)
    quantity: int = Field(ge=0)


inventory_adapter = TypeAdapter(list[InventoryItem])
```

Application usage:

``` python
from pathlib import Path

from .json_reader import read_json
from .models import InventoryItem, inventory_adapter


def load_inventory(file: Path) -> list[InventoryItem]:
    return inventory_adapter.validate_python(read_json(file))
```

The boundary is `external JSON -> object -> Pydantic validation -> typed application data`.

Missing files, malformed JSON and invalid records raise errors. Handle these explicitly at the application boundary; do not silently discard invalid records or replace missing files with empty data unless that is an intentional requirement.

Strict Pydantic validation and rejection of unexpected fields are deliberate choices for this example. Relax them only when the integration contract requires coercion or forward compatibility.

## 7. Generate JSON Schema

A Pydantic model validates and represents data in Python. JSON Schema describes the contract in a portable format for other systems.

``` python
import json
from pathlib import Path

from .models import inventory_adapter


schema = inventory_adapter.json_schema()
Path("inventory.schema.json").write_text(
    json.dumps(schema, indent=2) + "\n", encoding="utf-8"
)
```

Generate schemas from models rather than maintaining duplicate definitions manually. JSON Schema is useful for APIs, MCP tools, LLM structured outputs and cross-language contracts. Not every custom Python validator or coercion rule is expressible in JSON Schema.

## 8. Environment configuration

Create `.env.example`:

``` dotenv
APP_ENV=development
INVENTORY_FILE=inventory_file.json
```

Copy it locally:

``` bash
cp .env.example .env
uv run --env-file .env my-project
```

Read mandatory configuration using the standard library:

``` python
import os

inventory_file: str = os.environ["INVENTORY_FILE"]
app_env: str = os.getenv("APP_ENV", "development")
```

`os.environ[...]` fails when a required variable is absent. Environment variables are strings. Use explicit conversion or `pydantic-settings` for more complex typed configuration (`uv add pydantic-settings`). Do not commit secrets.

## 9. Automated tests

`tests/test_models.py`:

``` python
import pytest
from pydantic import ValidationError

from my_project.models import inventory_adapter


def test_valid_inventory() -> None:
    items = inventory_adapter.validate_python([
        {"name": "Laptop", "category": "Electronics", "quantity": 12}
    ])
    assert items[0].quantity == 12


def test_negative_quantity_is_rejected() -> None:
    with pytest.raises(ValidationError):
        inventory_adapter.validate_python([
            {"name": "Laptop", "category": "Electronics", "quantity": -1}
        ])
```

Run tests with `uv run pytest`. Test normal behaviour, invalid inputs, boundary conditions and failure handling.

## 10. Linting and formatting

``` bash
uv run ruff check .
uv run ruff check --fix .
uv run ruff format .
uv run ruff format --check .
```

Review automatic fixes before committing. Ruff complements mypy; it does not replace static type checking.

## 11. Git configuration

`.gitignore`:

``` gitignore
.venv/
__pycache__/
*.py[cod]
.env
.env.*
!.env.example
.mypy_cache/
.ruff_cache/
.pytest_cache/
.coverage
htmlcov/
build/
dist/
*.egg-info/
```

Commit `pyproject.toml`, `uv.lock`, `.python-version`, source code, tests, README and `.env.example`. Commit generated JSON schemas if they are published contracts, and ensure they stay in sync with the models. Never commit `.venv` or secret configuration.

## 12. Quality gates and CI

Run from the repository root in a clean checkout with uv installed:

``` bash
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy src tests
uv run --locked pytest
```

All commands must pass before merging. Configure CI to stop on failure. A type-checking pass is not a substitute for runtime validation or behavioural tests.

## 13. Engineering checklist

-   [ ] Dependencies declared and locked with uv.
-   [ ] Python version and package structure established.
-   [ ] Strict mypy enabled and passing.
-   [ ] External data validated before domain processing.
-   [ ] Configuration externalised and secrets excluded from Git.
-   [ ] Ruff linting and formatting checks passing.
-   [ ] Automated tests passing.
-   [ ] CI enforces the same checks as local development.

## References

-   uv: https://docs.astral.sh/uv/
-   mypy: https://mypy.readthedocs.io/
-   Pydantic: https://docs.pydantic.dev/
-   Ruff: https://docs.astral.sh/ruff/
-   pytest: https://docs.pytest.org/


### Valid payload
curl -X POST http://localhost:8080/v1/message/add \
  -H "Content-Type: application/json" \
  -d '{
    "message": [
      {
        "role": "user",
        "content": "How does ReactEdge integrate with Magento?"
      }
    ],
    "user_id": "user-123",
    "max_tokens": 500
  }'

### Invalid payload
curl -X POST http://localhost:8080/v1/message/add \
  -H "Content-Type: application/json" \
  -d '{
    "message": "test",
    "user_id": "user-123",
    "max_tokens": 2
  }'  

docker network create observability
docker run -d \
  --network observability \
  --name jaeger \
  -e COLLECTOR_OTLP_ENABLED=true \
  -p 16686:16686 \
  -p 4317:4317 \
  -p 4318:4318 \
  jaegertracing/all-in-one:1.76.0


listen jaeger at: http://localhost:16686/?utm_source=chatgpt.com


curl -X POST http://localhost:8080/v1/message/generate \
  -H "Content-Type: application/json" \
  -d '{
    "message": [
      {
        "role": "user",
        "content": "How does ReactEdge integrate with Magento?"
      }
    ],
    "user_id": "user-123",
    "max_tokens": 500
  }'