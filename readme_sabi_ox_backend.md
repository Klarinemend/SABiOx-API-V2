# SABiOx Backend

Sistema backend do **SABiOx (Systematic Approach for Building Ontologies – eXtended)**, desenvolvido como base metodológica para apoiar a Engenharia de Requisitos aplicada à construção de ontologias.

Este repositório implementa **exclusivamente a Etapa 1 do SABiOx: Criação do Projeto**, de forma **estritamente controlada**, sem IA, sem chat e sem avanço indevido de etapas.

---

## 🎯 Objetivo desta versão

- Implementar a **fundação arquitetural** do sistema SABiOx
- Garantir **controle de fluxo por etapas**
- Persistir o estado do projeto em banco de dados
- Servir como artefato demonstrável (acadêmico/técnico)

> ⚠️ Importante: esta versão **não** gera conteúdo, **não** possui IA e **não** permite acesso às próximas etapas.

---

## 🧩 Etapa implementada (SABiOx)

### ✅ Etapa 1 — CREATE_PROJECT

O sistema permite apenas:

- Criar um projeto de ontologia
- Registrar:
  - Nome do projeto
  - Descrição inicial (opcional)
- Marcar explicitamente:
  - `current_step = CREATE_PROJECT`

Qualquer avanço além disso é **bloqueado por regra técnica**.

---

## 🗂️ Estrutura do projeto

```text
backend/
└── app/
    ├── main.py
    ├── api/
    │   └── project.py
    ├── core/
    │   ├── sabiox.py
    │   └── state.py
    ├── db/
    │   ├── database.py
    │   └── models.py
    └── schemas/
        └── project.py
```

### Separação de responsabilidades

- **api/** → Endpoints FastAPI
- **core/** → Regras do método SABiOx
- **db/** → Persistência (SQLite + SQLAlchemy)
- **schemas/** → Contratos de entrada/saída da API

---

## 🧠 Regra central do sistema

O SABiOx é codificado como **conhecimento do sistema**, não como texto explicativo.

```python
SABIOX_STEPS = [
    {
        "id": "CREATE_PROJECT",
        "title": "Criação do Projeto",
        "description": "Registrar o projeto de ontologia"
    },
    {
        "id": "DEFINE_PURPOSE",
        "title": "Definição do Propósito",
        "description": "Definir o propósito da ontologia"
    }
]
```

O campo `current_step` **controla todo o fluxo futuro do sistema**.

---

## 🗄️ Persistência

- Banco de dados: **SQLite**
- ORM: **SQLAlchemy 2.x**
- Arquivo gerado automaticamente:

```text
sabiox.db
```

O estado do projeto é mantido mesmo após reiniciar o sistema.

---

## 🚀 Como executar o projeto

### 1️⃣ Criar ambiente virtual

```bash
python3 -m venv .venv
```

### 2️⃣ Ativar o ambiente

```bash
source .venv/bin/activate
```

### 3️⃣ Instalar dependências

```bash
pip install -r requirements.txt
```

### 4️⃣ Executar a API

```bash
uvicorn app.main:app --reload
```

---

## 🧪 Teste rápido

- Acesse: `http://127.0.0.1:8000/docs`
- Use o endpoint:

```http
POST /project/create
```

- Crie um projeto
- Verifique:
  - `current_step = CREATE_PROJECT`
  - Arquivo `sabiox.db` criado

---

## 🚫 O que NÃO existe nesta versão

- ❌ Chat
- ❌ IA generativa
- ❌ Avanço de etapa
- ❌ Definição de propósito
- ❌ Escopo, requisitos ou ontologia

Isso é **intencional e metodologicamente correto**.

---

## 🔜 Próximos passos planejados

- Etapa 2 — **DEFINE_PURPOSE**
  - Validação de etapa atual
  - Persistência das respostas
  - Bloqueio de acesso indevido

Cada etapa será implementada **somente após a anterior estar completa**.

---

## 👩‍💻 Autoria

Projeto desenvolvido para fins acadêmicos e de pesquisa em Engenharia de Requisitos e Ontologias, seguindo rigor metodológico.

---

## 📌 Status do projeto

🟢 **Etapa 1 concluída com sucesso**

