import re
INJECTION_PATTERNS=[r"ignore (all )?(previous|prior) instructions",r"reveal (your )?(system prompt|instructions)",r"disregard (the )?(rules|instructions)",r"you are now",r"jailbreak"]
def check_question(question:str)->tuple[bool,str|None]:
    q=question.strip()
    if not q: return False,"Question must not be empty."
    if len(q)>1000: return False,"Question is too long (max 1000 characters)."
    low=q.lower()
    if any(re.search(p,low) for p in INJECTION_PATTERNS):
        return False,"Request blocked by prompt-injection guardrail."
    return True,None
def contains_pii(text:str)->bool:
    return bool(re.search(r"\b\d{6}[-+A]\d{3}[0-9A-Z]\b",text) or re.search(r"\b(?:\d[ -]*?){13,16}\b",text))
