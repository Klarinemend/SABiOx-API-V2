def tutor_response(step, user_input):
    return f"""
Você está na etapa {step}.
Vou te ajudar a refletir, não responder por você.

Considere:
- Por que isso é importante?
- Quem se beneficia?
"""

def purpose_guidance():
    return (
        "Etapa 2 — Definição do Propósito\n\n"
        "Pense no objetivo central da ontologia.\n"
        "Ela existe para apoiar qual atividade?\n\n"
        "Evite falar de funcionalidades ou detalhes técnicos."
    )
