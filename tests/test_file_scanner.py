"""
文件扫描器测试
"""

import shutil
import tempfile
from pathlib import Path

import pytest

from src.subtitle_finder.utils.file_scanner import FileScanner


@pytest.fixture
def temp_dir():
    """临时目录fixture"""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    # 清理临时目录
    shutil.rmtree(temp_path)


@pytest.fixture
def test_files_structure(temp_dir):
    """创建测试文件结构fixture"""
    # 根目录文件
    (temp_dir / "movie1.mp4").touch()
    (temp_dir / "movie1.nfo").touch()
    (temp_dir / "movie2.mkv").touch()
    (temp_dir / "tvshow.nfo").touch()
    (temp_dir / "readme.txt").touch()

    # 子目录文件
    subdir = temp_dir / "Season 1"
    subdir.mkdir()
    (subdir / "episode1.mp4").touch()
    (subdir / "episode1.nfo").touch()
    (subdir / "episode2.avi").touch()

    # 深层子目录
    deepdir = subdir / "extras"
    deepdir.mkdir()
    (deepdir / "behind_scenes.mov").touch()

    return temp_dir


@pytest.fixture
def scanner(test_files_structure):
    """文件扫描器fixture"""
    return FileScanner(test_files_structure)


def test_scan_nfo_files(scanner):
    """测试扫描NFO文件"""
    # 递归扫描
    nfo_files = list(scanner.scan_nfo_files(recursive=True))
    assert len(nfo_files) == 3  # movie1.nfo, tvshow.nfo, episode1.nfo

    # 非递归扫描
    nfo_files_shallow = list(scanner.scan_nfo_files(recursive=False))
    assert len(nfo_files_shallow) == 2  # movie1.nfo, tvshow.nfo


def test_scan_media_files(scanner):
    """测试扫描媒体文件"""
    # 递归扫描
    media_files = list(scanner.scan_media_files(recursive=True))
    assert len(media_files) == 5  # mp4, mkv, mp4, avi, mov

    # 非递归扫描
    media_files_shallow = list(scanner.scan_media_files(recursive=False))
    assert len(media_files_shallow) == 2  # movie1.mp4, movie2.mkv


def test_find_nfo_for_media(scanner, test_files_structure):
    """测试为媒体文件查找NFO"""
    movie1_path = test_files_structure / "movie1.mp4"
    nfo_path = scanner.find_nfo_for_media(movie1_path)
    assert nfo_path is not None
    assert nfo_path.name == "movie1.nfo"

    movie2_path = test_files_structure / "movie2.mkv"
    nfo_path = scanner.find_nfo_for_media(movie2_path)
    # movie2没有同名NFO，但会承到tvshow.nfo作为标准名匹配
    assert nfo_path is not None
    assert nfo_path.name == "tvshow.nfo"


def test_get_media_nfo_pairs(scanner):
    """测试获取媒体文件和NFO文件配对"""
    pairs = list(scanner.get_media_nfo_pairs(recursive=True))
    assert len(pairs) == 5  # 5个媒体文件

    # 检查第一个配对（movie1应该有NFO）
    media_file, nfo_file = pairs[0]
    if media_file.name == "movie1.mp4":
        assert nfo_file is not None
        assert nfo_file.name == "movie1.nfo"


def test_get_directory_stats(scanner):
    """测试获取目录统计信息"""
    stats = scanner.get_directory_stats(recursive=True)

    assert stats["total_nfo_files"] == 3
    assert stats["total_media_files"] == 5
    assert (
        stats["media_with_nfo"] == 3
    )  # movie1有同名NFO，movie2找到tvshow.nfo，episode1有同名NFO
    assert stats["media_without_nfo"] == 2  # episode2.avi和behind_scenes.mov没有NFO
    assert abs(stats["nfo_coverage"] - 0.6) < 0.1  # 3/5 = 0.6


def test_invalid_path(temp_dir):
    """测试无效路径"""
    with pytest.raises(FileNotFoundError):
        FileScanner(Path("/nonexistent/path"))

    # 测试传入文件而不是目录
    test_file = temp_dir / "test.txt"
    test_file.touch()
    with pytest.raises(NotADirectoryError):
        FileScanner(test_file)
