"""
NFO解析器测试
"""

import pytest
import tempfile
from pathlib import Path
from datetime import datetime

from src.subtitle_finder.core.nfo_parser import NFOParser


@pytest.fixture
def parser():
    """NFO解析器fixture"""
    return NFOParser()


@pytest.fixture
def temp_dir():
    """临时目录fixture"""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    # 清理临时文件
    for file in temp_path.rglob("*"):
        if file.is_file():
            file.unlink()
    temp_path.rmdir()


@pytest.fixture
def create_test_nfo(temp_dir):
    """创建测试用NFO文件的工厂函数"""

    def _create_test_nfo(filename: str, content: str) -> Path:
        nfo_path = temp_dir / filename
        nfo_path.write_text(content, encoding="utf-8")
        return nfo_path

    return _create_test_nfo


def test_parse_movie_nfo(parser, create_test_nfo):
    """测试解析电影NFO文件"""
    movie_nfo_content = """<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>
<movie>
    <title>肖申克的救赎</title>
    <originaltitle>The Shawshank Redemption</originaltitle>
    <year>1994</year>
    <plot>银行家安迪被冤枉杀害了妻子及其情人，被判终身监禁，他被送到了肖申克监狱。</plot>
    <genre>剧情</genre>
    <genre>犯罪</genre>
    <director>弗兰克·德拉邦特</director>
    <rating>9.7</rating>
    <runtime>142</runtime>
    <premiered>1994-09-23</premiered>
    <actor>
        <name>蒂姆·罗宾斯</name>
        <role>安迪·杜佛兰</role>
    </actor>
    <actor>
        <name>摩根·弗里曼</name>
        <role>埃利斯·博伊德·瑞德</role>
    </actor>
</movie>"""

    nfo_path = create_test_nfo("movie.nfo", movie_nfo_content)
    result = parser.parse_file(nfo_path)

    assert result is not None
    assert result["type"] == "movie"
    assert result["title"] == "肖申克的救赎"
    assert result["original_title"] == "The Shawshank Redemption"
    assert result["year"] == 1994
    assert result["rating"] == 9.7
    assert result["runtime"] == 142
    assert len(result["genre"]) == 2
    assert "剧情" in result["genre"]
    assert len(result["actor"]) == 2
    assert result["actor"][0]["name"] == "蒂姆·罗宾斯"


def test_parse_tvshow_nfo(parser, create_test_nfo):
    """测试解析电视剧NFO文件"""
    tvshow_nfo_content = """<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>
<tvshow>
    <title>权力的游戏</title>
    <originaltitle>Game of Thrones</originaltitle>
    <year>2011</year>
    <plot>在虚构的维斯特洛大陆上，有七个王国并存...</plot>
    <genre>剧情</genre>
    <genre>奇幻</genre>
    <premiered>2011-04-17</premiered>
    <status>Ended</status>
</tvshow>"""

    nfo_path = create_test_nfo("tvshow.nfo", tvshow_nfo_content)
    result = parser.parse_file(nfo_path)

    assert result is not None
    assert result["type"] == "tvshow"
    assert result["title"] == "权力的游戏"
    assert result["status"] == "Ended"


def test_parse_episode_nfo(parser, create_test_nfo):
    """测试解析剧集NFO文件"""
    episode_nfo_content = """<?xml version="1.0" encoding="UTF-8" standalone="yes" ?>
<episodedetails>
    <title>权力的游戏</title>
    <plot>第一集的故事...</plot>
    <season>1</season>
    <episode>1</episode>
    <aired>2011-04-17</aired>
    <rating>9.0</rating>
    <runtime>62</runtime>
</episodedetails>"""

    nfo_path = create_test_nfo("episode.nfo", episode_nfo_content)
    result = parser.parse_file(nfo_path)

    assert result is not None
    assert result["type"] == "episode"
    assert result["season"] == 1
    assert result["episode"] == 1
    assert result["rating"] == 9.0


def test_parse_invalid_file(parser, temp_dir):
    """测试解析无效文件"""
    # 测试不存在的文件
    result = parser.parse_file(Path("nonexistent.nfo"))
    assert result is None

    # 测试非NFO文件
    txt_path = temp_dir / "test.txt"
    txt_path.write_text("not an nfo file")
    result = parser.parse_file(txt_path)
    assert result is None


def test_parse_malformed_xml(parser, create_test_nfo):
    """测试解析格式错误的XML"""
    malformed_content = """<?xml version="1.0" encoding="UTF-8" ?>
<movie>
    <title>测试电影
    <year>2023</year>
</movie>"""

    nfo_path = create_test_nfo("malformed.nfo", malformed_content)
    result = parser.parse_file(nfo_path)
    assert result is None


def test_parse_generic_nfo(parser, create_test_nfo):
    """测试解析通用NFO文件"""
    generic_content = """<?xml version="1.0" encoding="UTF-8" ?>
<media>
    <title>未知类型媒体</title>
    <year>2023</year>
    <plot>这是一个未知类型的媒体文件</plot>
</media>"""

    nfo_path = create_test_nfo("generic.nfo", generic_content)
    result = parser.parse_file(nfo_path)

    assert result is not None
    assert result["type"] == "unknown"
    assert result["title"] == "未知类型媒体"
