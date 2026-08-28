from runtime.prompts.system import *
from runtime.prompts.company import *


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