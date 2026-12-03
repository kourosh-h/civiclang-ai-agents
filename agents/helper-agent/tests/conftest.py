import asyncio
from pathlib import Path

import pytest

from helper_agent.config import Limits, Settings
from helper_agent.ingest import build_index
from helper_agent.knowledge import Knowledge

SAMPLE = Path(__file__).resolve().parents[1] / "data" / "demo"


@pytest.fixture(scope="session")
def index_dir(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("index")
    build_index(SAMPLE, out)
    return out


@pytest.fixture(scope="session")
def kb(index_dir) -> Knowledge:
    return Knowledge(index_dir)


@pytest.fixture
def settings(index_dir, tmp_path) -> Settings:
    return Settings(model="claude-haiku-5-5", index_dir=index_dir, state_dir=tmp_path / "state", limits=Limits())


def run(coro):
    return asyncio.run(coro)
