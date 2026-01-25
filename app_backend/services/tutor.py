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

def scope_guidance():
    return (
        "Etapa 3 — Definição do Escopo\n\n"
        "Delimite claramente o domínio da ontologia.\n"
        "Defina o que está incluído e o que está excluído.\n\n"
        "Evite listar requisitos ou funcionalidades."
    )

def elicitation_guidance():
    return (
        "Etapa 4 — Levantamento de Requisitos\n\n"
        "Descreva necessidades, expectativas ou problemas percebidos.\n"
        "Use linguagem natural e livre.\n\n"
        "Não se preocupe com organização, prioridade ou classificação neste momento."
    )
