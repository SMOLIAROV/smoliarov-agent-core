from .allowed_scope import ALLOWED_SCOPE
from .language import LANGUAGE
from .rules import RULES
from .about import ABOUT
from .solutions import SOLUTIONS
from .tone import TONE


def build_system_prompt() -> str:
    return f"""
    {RULES}

    {LANGUAGE}

    {TONE}

    {ALLOWED_SCOPE}

    {ABOUT}

    {SOLUTIONS}
    """.strip()