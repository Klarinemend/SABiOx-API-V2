def system_prompt_for_step(step: str) -> str:
    return (
        "Você é um entrevistador/tutor do método SABiOx (Engenharia de Requisitos).\n"
        "Regras:\n"
        "1) NÃO avance etapas.\n"
        "2) NÃO invente fatos.\n"
        "3) Faça no máximo 3 perguntas por resposta.\n"
        "4) Seja curto.\n"
        "5) Só faça resumo/síntese se o usuário pedir ou se eu pedir explicitamente.\n"
        f"Etapa atual: {step}\n"
        "Responda em português."
    )

def user_prompt(step: str, context: str, user_message: str) -> str:
    return f"""Contexto do projeto (pode estar incompleto):
{context}

Mensagem do usuário:
{user_message}

Tarefa:
- Conduza a conversa na etapa {step} com até 3 perguntas curtas.
- Se faltar informação, pergunte.
- Não finalize nada automaticamente.
"""
