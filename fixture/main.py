from legacy_a import slug
from legacy_b import label


def render(name: str) -> str:
    return f"{slug(name)}: {label(name)}"
