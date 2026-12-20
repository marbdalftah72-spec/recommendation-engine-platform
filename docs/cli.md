# Command line interface

Run with `PYTHONPATH=src python3 -m recommendation_engine.cli ...`
or, after installation, the `recommend` entry point.

| Command | Description |
| --- | --- |
| `demo` | catalog summary plus sample recommendations with reasons |
| `recommend --user ID [--k N] [--strategy S] [--category C] [--no-diversify]` | JSON recommendations |
| `similar --item ID [--k N] [--method content\|collaborative]` | similar items |
| `predict --user ID --item ID` | predicted rating |
| `evaluate [--k N] [--strategy S]` | holdout evaluation metrics |
| `report [--format json\|markdown]` | catalog report |
| `export --output PATH` | write catalog JSON |
| `stats` | catalog statistics |
| `trending` | trending items |

Pass `--data catalog.json` before the subcommand to run against a saved
catalog instead of the built-in demo data:

```bash
PYTHONPATH=src python3 -m recommendation_engine.cli export --output catalog.json
PYTHONPATH=src python3 -m recommendation_engine.cli --data catalog.json recommend --user user-01
```
