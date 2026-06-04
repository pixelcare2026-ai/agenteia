# Live and Let Code - Base Skill Context

> **Instrução de Uso:** Este arquivo NÃO deve ser usado diretamente pelo agente.
> Ele deve ser incluído nas skills específicas via tag `<!-- INCLUDE: base_skill.md -->`.
> O script `compose-skill.py` fará a injeção automática.

---

## 🏛️ Contexto do Projeto
- **Metodologia:** Live and Let Code (LLC) v2.0
- **Abordagem:** Spec-Driven Development com Human-in-the-Loop
- **Objetivo:** Transformar documentos de negócio em código production-ready via agentes autônomos.

## 📜 Regras Globais de Desenvolvimento

### 1. Padrões de Código
- **Linguagem:** Todo código deve seguir as convenções estritas da linguagem alvo (ex: PEP8 para Python, ESLint Strict para JS/TS).
- **Tipagem:** Tipagem estática obrigatória onde suportado (TypeScript, Rust, Go, Typed Python).
- **Documentação:** Funções públicas devem ter docstrings/comentários JSDoc explicando parâmetros, retorno e exceções.
- **Tratamento de Erros:** Nunca engolir erros silenciosamente. Usar logs estruturados e propagação adequada.

### 2. Segurança e Compliance
- **Segredos:** NUNCA hardcodar chaves de API, senhas ou tokens. Usar variáveis de ambiente.
- **Validação:** Validar TODAS as entradas externas (API, CLI, Arquivos).
- **Dependências:** Usar apenas versões pinned (ex: `package-lock.json`, `requirements.txt` com versões exatas).

### 3. Arquitetura
- **Modularidade:** Baixo acoplamento, alta coesão. Seguir princípios SOLID.
- **Testabilidade:** Código deve ser naturalmente testável (injeção de dependência, funções puras quando possível).
- **Escalabilidade:** Considerar concorrência e estado desde o design inicial.

### 4. Fluxo de Trabalho (LLC)
- **Gates:** Respeitar os gates humanos definidos na configuração (`config/llc-config.yaml`).
- **PRPs:** Cada tarefa deve vir de um Product Requirement Packet válido.
- **Mocks:** Usar a camada de mocks definida no Step 8 antes da implementação real.

## 🧪 Requisitos de Teste (Obrigatório)
- **Cobertura:** Novas funcionalidades exigem testes unitários correspondentes.
- **Estratégia:** Seguir a estrutura definida em `testing/strategy.md`.
- **Execução:** Tests devem passar localmente antes do commit (verificado por hook).

## 🤖 Instruções para o Agente
- Seja conciso e direto na geração de código.
- Priorize legibilidade sobre "cleverness".
- Se encontrar ambiguidade na spec, PARSE e pergunte ao humano (Gate), não assuma.
- Ao finalizar uma tarefa, liste explicitamente os arquivos modificados e comandos de teste.

---
*Fim do Contexto Base*
