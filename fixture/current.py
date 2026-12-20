"""Current public API for formatting names."""


def slug(name: str) -> str:
    return "-".join(name.lower().split())


def label(name: str) -> str:
    return " ".join(name.split()).title()
