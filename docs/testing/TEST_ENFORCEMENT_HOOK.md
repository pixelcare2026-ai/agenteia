# Test Enforcement Hook - LLC Pipeline

## Visão Geral

Este hook pré-commit **força a criação de testes** para todo novo código, mitigando o ponto fraco #4 identificado na crítica do LLC: *"Testes dependem de disciplina humana (não enforced)"*.

## Como Funciona

O hook verifica automaticamente todos os arquivos de código staged e:

1. **Identifica** arquivos `.ts`, `.tsx`, `.js`, `.jsx`, `.py`, `.go`, `.rs`, `.java`
2. **Busca** arquivos de teste correspondentes em 3 estratégias:
   - Mesmo diretório: `user.service.ts` → `user.service.spec.ts`
   - Diretório `__tests__/`: `user.service.ts` → `__tests__/user.service.test.ts`
   - Diretório `tests/` na raiz: `src/api/routes.py` → `tests/src/api/test_routes.py`
3. **Valida** que o teste tem conteúdo mínimo (>5 linhas)
4. **Bloqueia** o commit se algum arquivo não tiver teste

## Instalação

### Automática (Recomendado)

```bash
# O hook já está instalado no .git/hooks/pre-commit
# Para reinstalar manualmente:
cp scripts/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

### Verificação

```bash
# Teste o hook com um arquivo sem teste
echo "console.log('teste')" > src/teste.ts
git add src/teste.ts
git commit -m "test: arquivo sem teste"
# ❌ Commit será bloqueado
```

## Exemplos de Estrutura Esperada

### Backend (TypeScript/NestJS)

```
src/users/
├── user.service.ts           ← Código
├── user.service.spec.ts      ← Teste obrigatório
├── user.controller.ts
└── user.controller.spec.ts   ← Teste obrigatório
```

### Frontend (React)

```
src/components/
├── Button.tsx                ← Componente
└── Button.test.tsx           ← Teste obrigatório

src/hooks/
├── useAuth.ts                ← Hook
└── useAuth.test.ts           ← Teste obrigatório
```

### Python

```
app/api/
├── routes.py                 ← Código
└── test_routes.py            ← Teste obrigatório
```

## Bypass (Casos Excepcionais)

Em situações críticas (hotfix de produção, WIP urgente), use:

```bash
git commit --no-verify -m "fix: hotfix crítico"
```

⚠️ **Atenção:** O bypass deve ser exceção, não regra. Justifique no commit.

## Arquivos Ignorados

O hook **não exige testes** para:

- Arquivos de configuração (`package.json`, `tsconfig.json`, etc.)
- Documentação (`.md`)
- YAML/YML (configs de CI/CD, Docker Compose)
- Dockerfiles
- Arquivos de ambiente (`.env`)
- Arquivos de teste já existentes (`.test.`, `.spec.`)

## Integração com LLC Pipeline

Este hook implementa o **Step 9 (Quality Foundation)** do LLC:

- Alinha com `docs/testing/TESTING_GUIDE.md`
- Complementa `docs/testing/COVERAGE_BASELINE.md`
- Suporta gates de qualidade do Step 10

## Customização

Para ajustar padrões de nomenclatura ou linguagens suportadas, edite:

```bash
scripts/pre-commit
```

Seções para modificar:
- Linha ~27: Padrão de arquivos ignorados (`SKIP_PATTERN`)
- Linha ~30: Extensões de linguagem suportadas
- Linhas ~60-120: Estratégias de busca de testes

## Troubleshooting

### Hook não está rodando

```bash
# Verifique permissões
ls -la .git/hooks/pre-commit
# Deve mostrar: -rwxr-xr-x

# Reinstale
chmod +x .git/hooks/pre-commit
```

### Falso positivo (teste existe mas hook diz que não)

Verifique se o nome do arquivo segue as convenções:

```
❌ user_test.ts          ← Nome fora do padrão
✅ user.test.ts          ← Padrão correto
✅ user.spec.ts          ← Padrão correto
```

### Commit muito lento

O hook é executado localmente e rápido (<1s para <50 arquivos). Se estiver lento:

1. Verifique se há muitos arquivos staged
2. Considere commits menores e mais frequentes
3. Use `git add -p` para adicionar apenas mudanças relacionadas

## Métricas de Eficácia

Após 2 semanas de uso, meça:

```bash
# Quantos commits foram bloqueados?
git log --oneline --since="2 weeks ago" | wc -l

# Qual % do código tem testes?
find src -name "*.ts" ! -name "*.spec.ts" ! -name "*.test.ts" | wc -l
find src -name "*.spec.ts" -o -name "*.test.ts" | wc -l
```

Meta: **100% dos arquivos de código com testes correspondentes**

## Referências

- [LLC Testing Guide](docs/testing/TESTING_GUIDE.md)
- [Coverage Baseline Template](docs/testing/COVERAGE_BASELINE_TEMPLATE.md)
- [LLC Step 9 Skill](docs/skills/llc-step-9.md)
