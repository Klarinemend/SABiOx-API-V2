from sqlalchemy import Column, String, Text, Integer, Boolean, DateTime, ForeignKey
from datetime import datetime, timezone
from app_backend.db.database import Base


# ============================================================================
# PROJETO BASE
# ============================================================================

class ProjectDB(Base):
    __tablename__ = "projects"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    current_step = Column(String, nullable=False)


# ============================================================================
# ETAPA 1: PROPÓSITO
# ============================================================================

class PurposeDB(Base):
    __tablename__ = "purposes"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    objective = Column(Text, nullable=False)
    motivation = Column(Text, nullable=True)
    intended_use = Column(Text, nullable=True)


# ============================================================================
# ETAPA 2: ESCOPO
# ============================================================================

class ScopeDB(Base):
    __tablename__ = "scopes"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    domain_description = Column(Text, nullable=False)
    in_scope = Column(Text, nullable=False)
    out_scope = Column(Text, nullable=True)
    stakeholders = Column(Text, nullable=True)
    context = Column(Text, nullable=True)

    version = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


# ============================================================================
# ETAPA 4: LEVANTAMENTO DE REQUISITOS
# ============================================================================

class RequirementDraftDB(Base):
    __tablename__ = "requirement_drafts"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    content = Column(Text, nullable=False)

    version = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


# ============================================================================
# ETAPA 5: ANÁLISE DE REQUISITOS (HÍBRIDO)
# ============================================================================

class AnalyzedRequirementDB(Base):
    """
    Análise estruturada de requisitos individuais.
    Permite consultas granulares e rastreabilidade por requisito.
    """
    __tablename__ = "analyzed_requirements"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    # Referência ao draft analisado
    draft_version = Column(Integer, nullable=False)

    # Conteúdo estruturado
    description = Column(Text, nullable=False)
    requirement_type = Column(String, nullable=False)  # funcional, não-funcional, restrição, domínio

    conflicts = Column(Text, nullable=True)
    dependencies = Column(Text, nullable=True)

    # Referência à sessão de análise (NOVO)
    analysis_session_id = Column(String, ForeignKey("requirement_analysis_sessions.id"), nullable=True)

    version = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class RequirementAnalysisSessionDB(Base):
    """
    Síntese narrativa da análise de requisitos.
    Captura o raciocínio geral, ambiguidades identificadas e lacunas.
    COMPLEMENTA (não substitui) a análise estruturada.
    """
    __tablename__ = "requirement_analysis_sessions"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    # Síntese narrativa
    analysis_text = Column(Text, nullable=False)
    
    # Referência aos requisitos analisados estruturadamente
    analyzed_requirements_version = Column(Integer, nullable=False)

    version = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


# ============================================================================
# ETAPA 6: PRIORIZAÇÃO DE REQUISITOS (HÍBRIDO)
# ============================================================================

class PrioritizationSessionDB(Base):
    """
    Sessão de priorização: captura o método usado e o raciocínio geral.
    Uma sessão pode gerar múltiplas prioridades individuais.
    """
    __tablename__ = "prioritization_sessions"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    # Referência à análise que fundamentou esta priorização
    analysis_session_version = Column(Integer, nullable=False)

    # Contexto narrativo
    rationale = Column(Text, nullable=True)  # Raciocínio geral
    method_used = Column(String, nullable=True)  # MoSCoW, Kano, Valor x Risco, etc.

    version = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class RequirementPriorityDB(Base):
    """
    Prioridade individual de cada requisito.
    Permite consultas SQL eficientes (ex: listar requisitos de alta prioridade).
    Vinculada a uma sessão de priorização para contexto.
    """
    __tablename__ = "requirement_priorities"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False)

    # Referência à sessão de priorização (NOVO)
    prioritization_session_id = Column(
        String, 
        ForeignKey("prioritization_sessions.id"), 
        nullable=False
    )

    # Dados de priorização
    requirement_ref = Column(String, nullable=False)  # ID ou descrição curta do requisito
    priority_level = Column(Integer, nullable=False)  # 1 = baixa, 2 = média, 3 = alta

    justification = Column(Text, nullable=True)  # Justificativa específica deste requisito

    version = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
class ChatSessionDB(Base):
    __tablename__ = "chat_sessions"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False, index=True)

    # Pendências por etapa (rascunhos não-oficiais)
    pending_project_name = Column(Text, nullable=True)       # Etapa 1
    pending_purpose_text = Column(Text, nullable=True)       # Etapa 2
    pending_scope_text = Column(Text, nullable=True)         # Etapa 3
    pending_requirements_text = Column(Text, nullable=True)  # Etapa 4 (opcional)
    pending_analysis_text = Column(Text, nullable=True)      # Etapa 5 (você já tinha)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class ChatMessageDB(Base):
    __tablename__ = "chat_messages"

    id = Column(String, primary_key=True, index=True)
    project_id = Column(String, ForeignKey("projects.id"), nullable=False, index=True)

    role = Column(String, nullable=False)   # "user" | "assistant"
    step = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))