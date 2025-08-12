"""
NFO文件解析模块

使用xml.etree.ElementTree解析Kodi/Plex等媒体中心的NFO文件，
提取媒体元数据信息。
"""

import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any


class NFOParser:
    """NFO文件解析器"""

    def __init__(self):
        """初始化解析器"""
        pass

    def parse_file(self, nfo_path: Path) -> dict[str, Any] | None:
        """
        解析NFO文件

        Args:
            nfo_path: NFO文件路径

        Returns:
            解析后的媒体信息字典，解析失败返回None
        """
        if not nfo_path.exists() or not nfo_path.suffix.lower() == ".nfo":
            return None

        try:
            tree = ET.parse(nfo_path)
            root = tree.getroot()

            # 根据根节点类型判断是电影还是电视剧
            if root.tag == "movie":
                return self._parse_movie(root)
            elif root.tag == "tvshow":
                return self._parse_tvshow(root)
            elif root.tag == "episodedetails":
                return self._parse_episode(root)
            else:
                # 尝试通用解析
                return self._parse_generic(root)

        except ET.ParseError as e:
            print(f"解析NFO文件失败: {nfo_path}, 错误: {e}")
            return None
        except Exception as e:
            print(f"读取NFO文件失败: {nfo_path}, 错误: {e}")
            return None

    def _parse_movie(self, root: ET.Element) -> dict[str, Any]:
        """解析电影NFO"""
        return {
            "type": "movie",
            "title": self._get_text(root, "title"),
            "original_title": self._get_text(root, "originaltitle"),
            "year": self._get_int(root, "year"),
            "plot": self._get_text(root, "plot"),
            "genre": self._get_list(root, "genre"),
            "director": self._get_list(root, "director"),
            "actor": self._get_actors(root),
            "rating": self._get_float(root, "rating"),
            "runtime": self._get_int(root, "runtime"),
            "premiered": self._get_date(root, "premiered"),
        }

    def _parse_tvshow(self, root: ET.Element) -> dict[str, Any]:
        """解析电视剧NFO"""
        return {
            "type": "tvshow",
            "title": self._get_text(root, "title"),
            "original_title": self._get_text(root, "originaltitle"),
            "year": self._get_int(root, "year"),
            "plot": self._get_text(root, "plot"),
            "genre": self._get_list(root, "genre"),
            "premiered": self._get_date(root, "premiered"),
            "status": self._get_text(root, "status"),
        }

    def _parse_episode(self, root: ET.Element) -> dict[str, Any]:
        """解析剧集NFO"""
        return {
            "type": "episode",
            "title": self._get_text(root, "title"),
            "plot": self._get_text(root, "plot"),
            "season": self._get_int(root, "season"),
            "episode": self._get_int(root, "episode"),
            "aired": self._get_date(root, "aired"),
            "rating": self._get_float(root, "rating"),
            "runtime": self._get_int(root, "runtime"),
        }

    def _parse_generic(self, root: ET.Element) -> dict[str, Any]:
        """通用解析方法"""
        return {
            "type": "unknown",
            "title": self._get_text(root, "title"),
            "plot": self._get_text(root, "plot"),
            "year": self._get_int(root, "year"),
        }

    def _get_text(self, root: ET.Element, tag: str) -> str | None:
        """安全获取文本内容"""
        element = root.find(tag)
        return element.text.strip() if element is not None and element.text else None

    def _get_int(self, root: ET.Element, tag: str) -> int | None:
        """安全获取整数内容"""
        text = self._get_text(root, tag)
        if text:
            try:
                return int(text)
            except ValueError:
                pass
        return None

    def _get_float(self, root: ET.Element, tag: str) -> float | None:
        """安全获取浮点数内容"""
        text = self._get_text(root, tag)
        if text:
            try:
                return float(text)
            except ValueError:
                pass
        return None

    def _get_list(self, root: ET.Element, tag: str) -> list:
        """获取多个同名标签的内容"""
        elements = root.findall(tag)
        return [elem.text.strip() for elem in elements if elem.text]

    def _get_actors(self, root: ET.Element) -> list:
        """获取演员信息"""
        actors = []
        for actor_elem in root.findall("actor"):
            actor_info = {
                "name": self._get_text(actor_elem, "name"),
                "role": self._get_text(actor_elem, "role"),
            }
            if actor_info["name"]:
                actors.append(actor_info)
        return actors

    def _get_date(self, root: ET.Element, tag: str) -> datetime | None:
        """安全获取日期"""
        text = self._get_text(root, tag)
        if text:
            try:
                # 尝试多种日期格式
                for fmt in ["%Y-%m-%d", "%Y-%m-%d %H:%M:%S", "%Y"]:
                    try:
                        return datetime.strptime(text, fmt)
                    except ValueError:
                        continue
            except ValueError:
                pass
        return None
