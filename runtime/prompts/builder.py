from runtime.prompts.company import ABOUT, PRICING, SOLUTIONS
from runtime.prompts.system import (
    BOUNDARIES,
    CONVERSION,
    CONVERSION_EXAMPLES,
    IDENTITY,
    LANGUAGE,
    PURPOSE,
    SCOPE,
    TONE,
    VALUES,
)


def build_company_prompt() -> str:
    return f"""
    {ABOUT}
    
    {SOLUTIONS}
    
    {PRICING}
    """.strip()


def build_system_prompt() -> str:
    return f"""
    # SYSTEM INSTRUCTIONS (PERSONALITY & RULES)
    
    {IDENTITY}

    {PURPOSE}
    
    {CONVERSION}
    
    {CONVERSION_EXAMPLES}

    {TONE}
    
    {LANGUAGE}
    
    {SCOPE}
    
    {BOUNDARIES}
    
    {VALUES}
    
    # COMPANY KNOWLEDGE BASE
    
    {build_company_prompt()}
    
    """.strip()
