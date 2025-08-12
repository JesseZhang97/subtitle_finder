"""
文件扫描工具

用于扫描目录中的NFO文件和媒体文件。
"""

import os
from collections.abc import Generator
from pathlib import Path


class FileScanner:
    """文件扫描器"""

    # 支持的媒体文件扩展名
    MEDIA_EXTENSIONS = {
        ".mp4",
        ".mkv",
        ".avi",
        ".mov",
        ".wmv",
        ".flv",
        ".m4v",
        ".rmvb",
        ".rm",
        ".3gp",
        ".ts",
        ".m2ts",
    }

    # NFO文件扩展名
    NFO_EXTENSIONS = {".nfo"}

    def __init__(self, root_path: Path):
        """
        初始化文件扫描器

        Args:
            root_path: 要扫描的根目录路径
        """
        self.root_path = Path(root_path)
        if not self.root_path.exists():
            raise FileNotFoundError(f"路径不存在: {root_path}")
        if not self.root_path.is_dir():
            raise NotADirectoryError(f"路径不是目录: {root_path}")

    def scan_nfo_files(self, recursive: bool = True) -> Generator[Path, None, None]:
        """
        扫描NFO文件

        Args:
            recursive: 是否递归扫描子目录

        Yields:
            找到的NFO文件路径
        """
        yield from self._scan_files_by_extension(
            self.NFO_EXTENSIONS, recursive=recursive
        )

    def scan_media_files(self, recursive: bool = True) -> Generator[Path, None, None]:
        """
        扫描媒体文件

        Args:
            recursive: 是否递归扫描子目录

        Yields:
            找到的媒体文件路径
        """
        yield from self._scan_files_by_extension(
            self.MEDIA_EXTENSIONS, recursive=recursive
        )

    def find_nfo_for_media(self, media_path: Path) -> Path | None:
        """
        为媒体文件查找对应的NFO文件

        Args:
            media_path: 媒体文件路径

        Returns:
            对应的NFO文件路径，如果未找到返回None
        """
        media_path = Path(media_path)
        media_dir = media_path.parent
        media_stem = media_path.stem

        nfo_path = media_dir / f"{media_stem}.nfo"
        if nfo_path.exists():
            return nfo_path
        return None

    def get_media_nfo_pairs(
        self, recursive: bool = True
    ) -> Generator[tuple[Path, Path | None], None, None]:
        """
        获取媒体文件和对应NFO文件的配对

        Args:
            recursive: 是否递归扫描子目录

        Yields:
            (媒体文件路径, NFO文件路径或None)的元组
        """
        for media_file in self.scan_media_files(recursive=recursive):
            nfo_file = self.find_nfo_for_media(media_file)
            yield (media_file, nfo_file)

    def _scan_files_by_extension(
        self, extensions: set, recursive: bool = True
    ) -> Generator[Path, None, None]:
        """
        按扩展名扫描文件

        Args:
            extensions: 要扫描的文件扩展名集合
            recursive: 是否递归扫描

        Yields:
            匹配的文件路径
        """
        if recursive:
            # 递归扫描
            for root, dirs, files in os.walk(self.root_path):
                root_path = Path(root)
                for file in files:
                    file_path = root_path / file
                    if file_path.suffix.lower() in extensions:
                        yield file_path
        else:
            # 只扫描当前目录
            for item in self.root_path.iterdir():
                if item.is_file() and item.suffix.lower() in extensions:
                    yield item

    def get_directory_stats(self, recursive: bool = True) -> dict:
        """
        获取目录统计信息

        Args:
            recursive: 是否递归统计

        Returns:
            包含统计信息的字典
        """
        nfo_files = list(self.scan_nfo_files(recursive=recursive))
        media_files = list(self.scan_media_files(recursive=recursive))

        # 统计有NFO文件的媒体文件数量
        media_with_nfo = 0
        for media_file in media_files:
            if self.find_nfo_for_media(media_file):
                media_with_nfo += 1

        return {
            "total_nfo_files": len(nfo_files),
            "total_media_files": len(media_files),
            "media_with_nfo": media_with_nfo,
            "media_without_nfo": len(media_files) - media_with_nfo,
            "nfo_coverage": media_with_nfo / len(media_files) if media_files else 0,
        }
