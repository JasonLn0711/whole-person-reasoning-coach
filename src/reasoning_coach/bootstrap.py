from dataclasses import dataclass
from pathlib import Path

from sqlalchemy.engine import Engine

from reasoning_coach.adapters.persistence.sqlite.engine import create_sqlite_engine


@dataclass(frozen=True, slots=True)
class Container:
    engine: Engine


def bootstrap(database_path: Path) -> Container:
    return Container(engine=create_sqlite_engine(database_path))
