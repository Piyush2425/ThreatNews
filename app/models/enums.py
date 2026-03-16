import enum


class ArticleStatus(str, enum.Enum):
    active = "active"
    archived = "archived"
    hidden = "hidden"
