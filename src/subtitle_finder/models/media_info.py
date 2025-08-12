"""
媒体信息数据模型

使用dataclass定义媒体文件的元数据结构。
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, Any
from pathlib import Path


@dataclass
class ActorInfo:
    """演员信息"""

    name: str
    role: Optional[str] = None


@dataclass
class BaseMediaInfo:
    """基础媒体信息"""

    title: Optional[str] = None
    original_title: Optional[str] = None
    plot: Optional[str] = None
    year: Optional[int] = None
    genre: list[str] = None
    rating: Optional[float] = None
    nfo_path: Optional[Path] = None

    def __post_init__(self):
        if self.genre is None:
            self.genre = []


@dataclass
class MovieInfo(BaseMediaInfo):
    """电影信息"""

    type: str = "movie"
    director: list[str] = None
    actor: list[ActorInfo] = None
    runtime: Optional[int] = None
    premiered: Optional[datetime] = None

    def __post_init__(self):
        super().__post_init__()
        if self.director is None:
            self.director = []
        if self.actor is None:
            self.actor = []


@dataclass
class TVShowInfo(BaseMediaInfo):
    """电视剧信息"""

    type: str = "tvshow"
    premiered: Optional[datetime] = None
    status: Optional[str] = None
    seasons: Optional[int] = None
    episodes: Optional[int] = None


@dataclass
class EpisodeInfo(BaseMediaInfo):
    """剧集信息"""

    type: str = "episode"
    season: Optional[int] = None
    episode: Optional[int] = None
    aired: Optional[datetime] = None
    runtime: Optional[int] = None


@dataclass
class UnknownMediaInfo(BaseMediaInfo):
    """未知类型媒体信息"""

    type: str = "unknown"


def create_media_info(
    nfo_data: dict[str, Any], nfo_path: Optional[Path] = None
) -> BaseMediaInfo:
    """
    根据NFO数据创建相应的媒体信息对象

    Args:
        nfo_data: NFO解析后的数据字典
        nfo_path: NFO文件路径

    Returns:
        对应类型的媒体信息对象
    """
    media_type = nfo_data.get("type", "unknown")

    # 公共数据
    common_data = {
        "title": nfo_data.get("title"),
        "original_title": nfo_data.get("original_title"),
        "plot": nfo_data.get("plot"),
        "year": nfo_data.get("year"),
        "genre": nfo_data.get("genre", []),
        "rating": nfo_data.get("rating"),
        "nfo_path": nfo_path,
    }

    if media_type == "movie":
        # 转换演员信息
        actors = []
        for actor_data in nfo_data.get("actor", []):
            if isinstance(actor_data, dict):
                actors.append(
                    ActorInfo(
                        name=actor_data.get("name", ""), role=actor_data.get("role")
                    )
                )

        return MovieInfo(
            **common_data,
            director=nfo_data.get("director", []),
            actor=actors,
            runtime=nfo_data.get("runtime"),
            premiered=nfo_data.get("premiered"),
        )

    elif media_type == "tvshow":
        return TVShowInfo(
            **common_data,
            premiered=nfo_data.get("premiered"),
            status=nfo_data.get("status"),
            seasons=nfo_data.get("seasons"),
            episodes=nfo_data.get("episodes"),
        )

    elif media_type == "episode":
        return EpisodeInfo(
            **common_data,
            season=nfo_data.get("season"),
            episode=nfo_data.get("episode"),
            aired=nfo_data.get("aired"),
            runtime=nfo_data.get("runtime"),
        )

    else:
        return UnknownMediaInfo(**common_data)
