"""
Emby真实测试文件解析
"""

from datetime import datetime
from pathlib import Path

import pytest

from src.subtitle_finder.core.nfo_parser import NFOParser


@pytest.fixture
def parser():
    """NFO解析器fixture"""
    return NFOParser()


@pytest.fixture
def fixtures_dir():
    """测试文件目录fixture"""
    return Path("./tests/fixtures/sample_nfo_files/")


def test_parse_movie_nfo(parser, fixtures_dir):
    """测试解析真实Emby电影NFO文件"""
    movie_nfo_path = fixtures_dir / "Taxi Driver (1976) Bluray-1080p.nfo"
    movie_nfo_content = parser.parse_file(movie_nfo_path)

    assert movie_nfo_content is not None
    assert movie_nfo_content["type"] == "movie"
    assert movie_nfo_content["title"] == "出租车司机"
