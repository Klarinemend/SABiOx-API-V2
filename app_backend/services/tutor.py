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

def tutor_for_step(step: str) -> str:
    if step == "CREATE_PROJECT":
        return (
            "Etapa 1 — Criação do Projeto\n\n"
            "Informe apenas o nome do projeto.\n"
            "Nenhuma outra definição será feita agora."
        )

    if step == "DEFINE_PURPOSE":
        return (
            "Etapa 2 — Definição do Propósito\n\n"
            "Explique por que a ontologia será criada.\n"
            "Qual problema ela pretende apoiar?"
        )

    if step == "DEFINE_SCOPE":
        return (
            "Etapa 3 — Definição do Escopo\n\n"
            "Descreva o domínio da ontologia.\n"
            "O que está dentro e fora do escopo?"
        )

    if step == "ELICIT_REQUIREMENTS":
        return (
            "Etapa 4 — Levantamento de Requisitos\n\n"
            "Liste necessidades, expectativas ou problemas.\n"
            "Use linguagem natural."
        )

    return "Etapa desconhecida."

def tutor_after_step(step: str):
    if step == "DEFINE_PURPOSE":
        return "Projeto criado. Agora vamos definir o propósito da ontologia."

    if step == "DEFINE_SCOPE":
        return "Propósito registrado. Vamos delimitar o escopo."

    if step == "ELICIT_REQUIREMENTS":
        return (
            "Escopo definido.\n\n"
            "Agora você pode levantar requisitos livremente.\n"
            "Quando quiser parar, informe que finalizou."
        )

    return tutor_for_step(step)


def analysis_guidance():
    return (
        "Etapa 5 — Análise de Requisitos\n\n"
        "Classifique os requisitos levantados.\n"
        "Identifique conflitos, dependências ou ambiguidades.\n\n"
        "Não defina prioridade ainda."
    )

def priority_guidance():
    return (
        "Etapa 6 — Priorização de Requisitos\n\n"
        "Compare os requisitos analisados.\n"
        "Atribua níveis de prioridade e justifique.\n\n"
        "Não resolva conflitos aqui — apenas explicite escolhas."
    )

def tutor_for_step(step: str) -> str:
    if step == "ANALYZE_REQUIREMENTS":
        return (
            "Etapa 5 — Análise de Requisitos\n\n"
            "Analise e estruture os requisitos levantados.\n"
            "Você pode registrar múltiplas análises.\n\n"
            "Quando terminar, envie confirmação."
        )

    if step == "PRIORITIZE_REQUIREMENTS":
        return (
            "Etapa 6 — Priorização de Requisitos\n\n"
            "Defina prioridades e justifique.\n"
            "Você pode revisar quantas vezes quiser.\n\n"
            "Confirme quando finalizar."
        )

    return tutor_for_step(step)
