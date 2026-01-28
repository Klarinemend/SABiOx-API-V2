from app_backend.services.tutor import tutor_for_step

def get_assistant_message(
    step: str,
    project=None,
    session=None,
    user_message: str | None = None,
) -> str:
    """
    Função ÚNICA responsável por gerar a mensagem do assistente.

    - Não altera estado
    - Não grava nada
    - Não avança etapa
    - Apenas retorna TEXTO

    Hoje: tutor fixo
    Amanhã: LLM (sem mudar o chat)
    """

    # 🔒 Modo seguro (baseline)
    return tutor_for_step(step)
