"""Ablation configurations, one TOML file each."""
from __future__ import annotations

import hashlib
import tomllib
from dataclasses import dataclass
from pathlib import Path

CONFIG_ROOT = Path(__file__).resolve().parent.parent / 'configs'
ORDER = ('baseline', 'plus_debug', 'plus_ast', 'debug_ast', 'full')


@dataclass(frozen=True)
class Config:
    name: str
    description: str
    max_retries: int
    ast_guard: bool
    sandbox: str
    digest: str


def load_config(name: str, root: Path = CONFIG_ROOT) -> Config:
    path = root / f'{name}.toml'
    if name not in ORDER or not path.is_file():
        raise ValueError(f'unknown config {name!r}; choose from {", ".join(ORDER)}')
    raw = path.read_bytes()
    data = tomllib.loads(raw.decode())
    if data.keys() != {'name', 'description', 'max_retries', 'ast_guard', 'sandbox'} or data['name'] != name:
        raise ValueError(f'{path.name}: unexpected fields or name')
    if data['sandbox'] not in ('local', 'docker') or not 0 <= data['max_retries'] <= 5:
        raise ValueError(f'{path.name}: invalid sandbox or max_retries')
    return Config(**data, digest=hashlib.sha256(raw).hexdigest()[:12])
