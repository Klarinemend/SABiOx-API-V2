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
            "Use linguagem natural.\n\n"
            "Quando terminar a elicitação, envie confirm=true."
        )

    if step == "ANALYZE_REQUIREMENTS":
        return (
            "Etapa 5 — Análise de Requisitos\n\n"
            "Aponte ambiguidades, conflitos, dependências e lacunas.\n"
            "Não priorize ainda.\n\n"
            "Envie sua síntese (message) e, quando estiver pronta, envie confirm=true."
        )

    if step == "PRIORITIZE_REQUIREMENTS":
        return (
            "Etapa 6 — Priorização de Requisitos\n\n"
            "Adicione itens incrementalmente no formato:\n"
            "REQ: <referência> | PRIORITY: <1-3> | JUST: <opcional>\n\n"
            "Quando terminar, envie confirm=true."
        )

    if step == "END_REQUIREMENTS_PHASE":
        return "Fase de requisitos encerrada. Próximo passo: etapa seguinte do SABiOx."

    return "Etapa desconhecida."


def tutor_after_step(step: str) -> str:
    if step == "DEFINE_PURPOSE":
        return "Projeto criado. Agora vamos definir o propósito da ontologia."

    if step == "DEFINE_SCOPE":
        return "Propósito registrado. Vamos delimitar o escopo."

    if step == "ELICIT_REQUIREMENTS":
        return "Escopo definido. Agora vamos levantar requisitos livremente."

    if step == "ANALYZE_REQUIREMENTS":
        return "Elicitação finalizada. Agora vamos analisar os requisitos."

    if step == "PRIORITIZE_REQUIREMENTS":
        return "Análise registrada. Agora vamos priorizar os requisitos."

    if step == "END_REQUIREMENTS_PHASE":
        return "Priorização confirmada. Fase de requisitos encerrada."

    return tutor_for_step(step)
