<div align="center">

<img src="assets/hero.svg" alt="Claude+: Sonnet executa, Opus aconselha, Haiku explora" width="100%"/>

<br/>

**Gaste menos tokens. Mantenha a qualidade. Sem mágica: só o que a documentação oficial da Anthropic recomenda, organizado, medido e instalável com um comando.**

<br/>

[![Licença: MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-14b8a6?style=for-the-badge)](LICENSE)
[![Base: docs oficiais](https://img.shields.io/badge/base-docs%20oficiais%20da%20Anthropic-4f46e5?style=for-the-badge)](Documenta%C3%A7%C3%A3o%20de%20Uso/README.md)
[![CI](https://img.shields.io/github/actions/workflow/status/carlos-dataengineer/claude-plus/ci.yml?branch=main&label=CI&style=for-the-badge)](https://github.com/carlos-dataengineer/claude-plus/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/carlos-dataengineer/claude-plus?style=for-the-badge&color=f59e0b)](https://github.com/carlos-dataengineer/claude-plus/releases/latest)

[**Instalar**](#-instalar-um-comando) ·
[**Como funciona**](#-como-funciona) ·
[**Painel de tokens**](#-painel-de-tokens) ·
[**O que vem dentro**](#-o-que-vem-dentro) ·
[**Armadilhas**](#%EF%B8%8F-armadilhas-que-custam-caro) ·
[**FAQ**](docs/faq.md) ·
[**English**](README.en.md)

</div>

---

## O problema

Quem usa Claude para trabalho de verdade bate sempre na mesma parede: **o modelo mais forte é caro e lento para tudo**, e o modelo mais barato **erra justamente nas decisões que importam**.

A resposta que a Anthropic documentou é simples e contraintuitiva: **não escolha um modelo. Escolha o papel de cada um.**

> O modelo barato dirige o trabalho de ponta a ponta. O modelo forte só é chamado nos momentos que decidem o resultado. Ler e buscar vão para um modelo pequeno, longe do seu contexto principal.

## Onde cada regra vale (v2)

| Ambiente | Regra |
|---|---|
| **Claude Code** | **Opus fixo.** No início de cada tarefa nova, uma mensagem curta recomenda o modelo pela dificuldade (simples → Haiku, média → Sonnet, complexa → Opus) e você escolhe. Sonnet ou Haiku rodam em subagente; o resultado volta ao Opus. Sem advisor. |
| **Chat e Cowork** | Método da documentação da Anthropic: **Sonnet executa, Opus aconselha, Haiku nos subagentes**, guiado pela skill (ela indica a hora do Opus e você troca no seletor). |

O restante desta página descreve o método da documentação, que vale no Chat e no Cowork.

## A ideia em 30 segundos

<div align="center">
<img src="assets/arquitetura.svg" alt="Arquitetura em 3 camadas: executor Sonnet, conselheiro Opus e subagentes" width="92%"/>
</div>

| Papel | Modelo | O que faz | O que **não** faz |
|---|---|---|---|
| **Executor** | Sonnet | Escreve, roda código, itera com as ferramentas, **decide quando pedir ajuda** | Não gasta Opus em passo de rotina |
| **Conselheiro** (advisor) | Opus | Lê a conversa inteira e devolve plano, correção ou sinal de parar | Não chama ferramentas, não fala com o usuário |
| **Subagentes** | Haiku (e Sonnet onde precisa) | Buscam e leem arquivos e páginas, rodam testes e devolvem **só o resumo** | Não enxergam o histórico da conversa |

Exemplo do dia a dia: você pede uma migração grande. O Sonnet explora o código, consulta o Opus antes de começar a escrever, manda o `executor-testes` rodar a suíte e trazer só o que falhou, e consulta o Opus de novo antes de dizer que terminou. Você paga Opus em duas respostas curtas, não na sessão inteira.

## Resultados publicados pela Anthropic

<div align="center">
<img src="assets/resultados.svg" alt="Haiku com conselheiro Opus foi de 19,7% para 41,2% no BrowseComp; Sonnet com conselheiro Opus ganhou 2,7 pontos e custou 11,9% menos no SWE-bench Multilingual" width="92%"/>
</div>

Os números vêm do artigo [The advisor strategy](https://claude.com/blog/the-advisor-strategy) (09/04/2026). **Dependem da tarefa**: a própria Anthropic recomenda medir na sua carga de trabalho. Este repositório não promete percentuais; ele organiza o método e mostra como medir (`/usage` e o [painel de tokens](#-painel-de-tokens)).

## ⚡ Instalar (um comando)

> Requer Claude Code conectado à API da Anthropic ou a uma assinatura. O advisor **não existe** no Amazon Bedrock, no Google Cloud Agent Platform nem no Microsoft Foundry. O painel precisa de Python 3.8+.

**Windows (PowerShell):**

```powershell
irm https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.ps1 | iex
```

**macOS e Linux:**

```bash
curl -fsSL https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.sh | bash
```

Isso instala as skills `eficiencia-plus` e `painel-plus`, os três subagentes, a regra padrão no `CLAUDE.md` e **já gera o painel de tokens** com o seu uso real. O instalador **não mexe** no seu `settings.json` a menos que você peça:

```powershell
$env:CLAUDE_PLUS_SETTINGS = '1'; irm https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.ps1 | iex
```

```bash
curl -fsSL https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/install.sh | bash -s -- --settings
```

| bash | PowerShell | Efeito |
|---|---|---|
| `--settings` | `CLAUDE_PLUS_SETTINGS=1` | Fixa o Opus (`"model": "opus"`) e retira as chaves da v1 (`advisorModel` e `CLAUDE_CODE_SUBAGENT_MODEL`), com backup antes |
| `--no-agents` | `CLAUDE_PLUS_NO_AGENTS=1` | Não instala os subagentes |
| `--no-always-on` | `CLAUDE_PLUS_NO_ALWAYS_ON=1` | Não escreve a regra no `CLAUDE.md` (a skill só age quando chamada) |
| `--no-painel` | `CLAUDE_PLUS_NO_PAINEL=1` | Não instala nem gera o painel |
| `--ref v2.0.0` | `CLAUDE_PLUS_REF=v2.0.0` | Instala uma versão específica |

Cuidados do instalador: faz backup do `CLAUDE.md` e do `settings.json` (`*.antes-claude-plus.bak`) antes da primeira alteração; no `CLAUDE.md`, só mexe dentro do bloco `<!-- claude-plus:inicio ... -->` / `<!-- claude-plus:fim -->`; não sobrescreve skill, subagente ou pasta com o mesmo nome que não seja do Claude+; pode rodar de novo para atualizar, sem duplicar nada.

**Depois de instalar**, abra uma sessão nova e:

| Comando | O que você deve ver |
|---|---|
| `/model` | O modelo da sessão (Opus) |
| Uma tarefa nova | A mensagem curta recomendando Haiku, Sonnet ou Opus |
| `/tasks` | O modelo real de cada subagente |
| `/usage` | Custo por modelo e a linha `Prompt cache (main)` |
| `/painel-plus` | O painel de tokens, aberto como artefato |

Passo a passo, instalação manual e verificação: [docs/guia-rapido.md](docs/guia-rapido.md).

### Como plugin do Claude Code

```text
/plugin marketplace add carlos-dataengineer/claude-plus
/plugin install claude-plus@claude-plus
```

O plugin traz as skills, os subagentes, o gerador do painel e um gancho que liga a regra padrão no início de cada sessão. Ele não altera o `settings.json`; para fixar o Opus, use o instalador com `--settings` ou `/model opus`.

### No app ou no site do Claude (claude.ai, Cowork)

Baixe `eficiencia-plus-skill.zip` na [página de releases](https://github.com/carlos-dataengineer/claude-plus/releases/latest) e envie em **Configurações > Capacidades > Skills**. Ali o advisor não existe como ferramenta, então a skill aplica só a parte de subagentes e de higiene de contexto. O painel depende dos registros locais do Claude Code e não funciona no app web.

## 📊 Painel de tokens

O painel lê os registros locais do Claude Code e mostra, com os **seus** números, como os tokens circulam e quanto você gasta por dia e por semana. É uma página em **abas**, cada uma ocupando a tela inteira, e funciona em dois modos:

| Modo | Como abrir | O que faz |
|---|---|---|
| **Ao vivo** (tempo real) | `/painel-plus`, ou `python ~/.claude/claude-plus/painel_vivo.py` e abrir `http://127.0.0.1:47850` | Um servidor local acompanha os registros enquanto são escritos. Cada resposta do Claude Code vira uma rajada de partículas na ligação certa, do tamanho dos tokens dela; contadores de hoje e da semana sobem na hora; o log mostra respostas reais; sem atividade, o fluxo desacelera e mostra "ocioso" |
| **Artefato** | `/painel-plus` (publica como artefato privado) | Foto do momento com o período em reprodução (um dia a cada 2 s). Abre em qualquer lugar, mas não lê dados em tempo real |

| Aba | O que mostra |
|---|---|
| **Ao vivo** | Indicadores e o fluxo com **seletor de mapa**: *Claude Code* (Você → Recomendação → Opus, com Sonnet e Haiku em subagente, dados reais) ou *Chat e Cowork* (método Sonnet → Opus → Haiku, ilustrativo). Antes: o fluxo você → executor → advisor, subagentes e cache, com rastros, tracejado correndo, ondas de chegada, anéis orbitais e varredura de radar |
| **Consumo** | Hoje, esta semana, semana passada e média por dia; metas diária e semanal com barra, projeção de fechamento e alerta; consumo diário (30 dias), por semana, composição de hoje e mapa de calor dia da semana × hora |
| **Monitor** | Ao vivo: tokens por segundo reais dos últimos 2 minutos e log de respostas reais. No artefato: reprodução do período e eventos simulados (identificados) |
| **Distribuição** | Tipos de token por papel e por modelo, linha do tempo por modelo e taxa de cache por dia |
| **Advisor e subagentes** | Constelação viva: cada tipo de subagente orbita o executor, com tamanho pelo gasto; as partículas voam até o subagente que acabou de rodar e cada chamada do advisor dispara um feixe. Mais: chamadas do advisor, quanto cada uma relê sem cache, modelo e gasto de cada subagente |
| **Configuração** | Medidor de saúde da configuração (anel animado), metas de consumo e alertas (os críticos pulsam): variável dos subagentes, `model:` de cada agente, par inválido, FORCE, leitura em Opus, cache baixo |
| **Sessões** | Linha "agora" crescendo ao vivo com o que chega desde que o painel abriu, sessões que mais gastaram e checklist dos 12 hábitos de economia |

**Metas:** a meta conta, por padrão, os tokens **sem cache lido** (entrada + gravado + saída), porque leitura de cache é barata e domina o volume. Dá para trocar para "só saída" ou "tudo". A projeção é `consumo até agora ÷ horas decorridas × 24` (dia) e `÷ dias decorridos × 7` (semana). São volumes de tokens, não dinheiro nem limite do plano (para isso, `/usage`).

**Segurança do modo ao vivo:** o servidor escuta só em `127.0.0.1`, recusa pedidos com outro `Host` (proteção contra DNS rebinding), não libera CORS, aceita gravar só as metas (`~/.claude/claude-plus/orcamento.json`) e usa apenas a biblioteca padrão do Python. Para encerrar: `python ~/.claude/claude-plus/painel_vivo.py --parar`.

Privacidade: o painel usa só números, nomes de modelo, data e hora e tipos de subagente. O texto das conversas e os nomes de projeto não entram.

**Vida em todas as abas:** cada resposta (real no modo ao vivo, da reprodução no artefato) passa por todas as abas: os números deslizam até o valor novo, "+X" sobe nos cartões de hoje, da semana e das metas, a linha do papel e do modelo que recebeu tokens acende, a hora atual pulsa no mapa de calor e a barra de hoje brilha. As listras das barras e o feixe na borda dos módulos correm mais rápido quando há atividade e desaceleram quando o Claude Code fica ocioso.

Movimento: o painel respeita a opção do sistema de reduzir animações. Se ela estiver ligada (no Windows, "Mostrar animações" desligado), clique em **ativar movimento** no topo; a escolha fica salva no navegador.

## 🧠 Como funciona (método para Chat e Cowork)

### Quando o Opus é chamado

<div align="center">
<img src="assets/fluxo-advisor.svg" alt="Linha do tempo com quatro consultas ao advisor: antes de escrever, ao travar, ao mudar de abordagem e antes de concluir" width="92%"/>
</div>

A regra que o instalador grava no [`CLAUDE.md`](ativacao/sempre-ativo.md) resume a recomendação oficial:

1. **Cedo**, depois de poucas leituras de orientação e **antes** do trabalho substancial. É a chamada que mais rende.
2. **Ao travar**: erro que se repete, falta de convergência, resultado que não encaixa.
3. **Ao mudar de abordagem.**
4. **Antes de concluir**, e só depois de tornar a entrega durável (salvar o arquivo, commitar), porque a chamada demora.

E uma regra de ouro sobre o conselho: **dê peso sério, mas confie na evidência.** Se um passo recomendado falha na prática ou o arquivo real contradiz o conselho, adapte e avise o conflito. Se os dados apontam para um lado e o advisor para outro, faça mais uma consulta perguntando qual restrição desempata.

### Qual ferramenta usar quando

```mermaid
flowchart TD
    A["Qual é a situação?"] --> B{"Tarefa longa, rotina no meio\ne o plano decide o resultado?"}
    B -- sim --> C["Advisor<br/>/advisor opus"]
    B -- não --> D{"O plano é a fase pesada\ne a execução é mecânica?"}
    D -- sim --> E["opusplan<br/>/model opusplan"]
    D -- não --> F{"A saída é longa e\nisolável do resto?"}
    F -- sim --> G["Subagente<br/>com model: haiku"]
    F -- não --> H{"Todo turno exige\no modelo mais forte?"}
    H -- sim --> I["/model opus"]
    H -- não --> J["Fique no Sonnet"]
```

### Um turno de ponta a ponta

```mermaid
sequenceDiagram
    autonumber
    participant V as Você
    participant S as Sonnet (executor)
    participant H as Haiku (subagentes)
    participant O as Opus (advisor)
    V->>S: pede a tarefa
    S->>H: busca arquivos, lê logs
    H-->>S: só o resumo
    S->>O: consulta antes de escrever
    O-->>S: plano
    S->>S: escreve e roda o código
    S->>H: roda a suíte de testes
    H-->>S: só as falhas
    S->>O: consulta antes de concluir (entrega já salva)
    O-->>S: aprova ou corrige
    S->>V: entrega
```

Mais detalhes: [docs/como-funciona.md](docs/como-funciona.md).

## 📦 O que vem dentro

```text
claude-plus/
├── skills/
│   ├── eficiencia-plus/       # Skill "Claude+" com o mapa completo (SKILL.md)
│   └── painel-plus/           # Skill que gera e abre o painel de tokens como artefato
├── agents/                    # Subagentes prontos
│   ├── explorador.md          #   herda o modelo da sessão · busca e leitura
│   ├── executor-testes.md     #   herda o modelo da sessão · roda testes
│   └── revisor.md             #   herda o modelo da sessão · revisão de código
├── painel/                    # gerar_painel.py, painel_vivo.py e painel_modelo.html
├── ativacao/sempre-ativo.md   # A regra padrão gravada no ~/.claude/CLAUDE.md
├── config/settings.json       # Opus fixo no Claude Code
├── docs/                      # Guia rápido, como funciona e FAQ
├── Documentação de Uso/       # Resumo de cada página oficial (7 fontes) + índice
├── assets/                    # As ilustrações (SVG) deste README
├── install.ps1 · install.sh   # Instaladores (um comando)
├── uninstall.ps1 · uninstall.sh
├── scripts/merge_settings.py  # Mescla as chaves no settings.json
├── .claude-plugin/ · hooks/   # Plugin e marketplace do Claude Code
└── tests/validate_repo.py     # Validação usada no CI
```

### A configuração do Claude Code em um olhar

```json
{
  "model": "opus"
}
```

## ⚠️ Armadilhas que custam caro

Estas são as que mais pegam gente. Todas estão na documentação oficial.

| # | Armadilha | Realidade |
|---|---|---|
| 1 | "Os subagentes já rodam em Haiku." | **Não rodam.** O Explore usa o modelo da conversa principal. Só roda em Haiku com `model: haiku` ou `CLAUDE_CODE_SUBAGENT_MODEL`. |
| 2 | "Posso configurar quantas vezes o Opus é chamado." | **Não.** No Claude Code quem decide é o executor; você só influencia pelo prompt. |
| 3 | "Haiku pode ser o conselheiro." | **Não.** Haiku chama o advisor, mas não pode ser advisor. O conselheiro precisa ter ranking igual ou maior que o modelo principal. |
| 4 | "`CLAUDE_CODE_SUBAGENT_MODEL=haiku` só afeta os subagentes do Claude+." | **Afeta todo subagente sem `model:`**, inclusive os seus e os de plugins. Declare `model:` nos que precisam de mais força. O painel lista quem seria afetado. |
| 5 | "Forço Haiku em todos os subagentes e pronto." | Com `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1`, o `model` de **todas** as definições é ignorado: o revisor também cai para Haiku. |
| 6 | "Troco de modelo quando quiser." | Cada modelo tem o seu cache. Trocar no meio da tarefa recomputa o histórico inteiro no turno seguinte. |
| 7 | "Se o par for inválido, vou ver um erro." | Se a API recusar o par, o Claude Code reenvia **sem advisor, em silêncio.** |

<div align="center">
<img src="assets/cache.svg" alt="O que quebra e o que mantém o cache de prompt" width="92%"/>
</div>

## Limites honestos

- O advisor é experimental. `DISABLE_TELEMETRY` e flags parecidas deixam o advisor desligado.
- A regra no `CLAUDE.md` ocupa um pouco de contexto em toda sessão; por isso ela é curta. Os detalhes ficam na skill, que só carrega quando é preciso.
- O painel mostra volume de tokens desta máquina, não dinheiro. Para custo, use `/usage`.
- Versões, aliases e pares aceitos mudam rápido. Reconfira a página oficial antes de afirmar um número de versão.

## Desinstalar

```powershell
irm https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/uninstall.ps1 | iex
```

```bash
curl -fsSL https://raw.githubusercontent.com/carlos-dataengineer/claude-plus/main/uninstall.sh | bash
```

Remove as skills, o painel, os subagentes do Claude+, o bloco do `CLAUDE.md` e as chaves do `settings.json` que ainda estiverem com o valor do Claude+. Os backups ficam onde estão.

## 🗺️ Roadmap

- [x] Mapa completo das 7 páginas oficiais
- [x] Skill, subagentes e instaladores de um comando (bash e PowerShell)
- [x] Painel de tokens com dados reais, aberto como artefato
- [ ] Hook de exemplo que filtra a saída de testes (o guia de custos descreve a técnica)
- [ ] Medições reais antes/depois com `/usage`, enviadas pela comunidade
- [ ] Versão do `settings.json` para equipes (configurações gerenciadas)

Tem uma ideia? Abra uma [issue](https://github.com/carlos-dataengineer/claude-plus/issues/new/choose).

## 🤝 Contribuindo

Contribuições são muito bem-vindas, principalmente **medições reais** e **correções quando a documentação oficial mudar**. Leia o [CONTRIBUTING.md](CONTRIBUTING.md) e o [SECURITY.md](SECURITY.md).

## 📚 Fontes oficiais

Tudo aqui deriva destas páginas, resumidas em [Documentação de Uso](Documenta%C3%A7%C3%A3o%20de%20Uso/README.md). Versões, aliases e pares de modelos mudam rápido: **reconfira a página original antes de citar um número de versão.**

- [The advisor strategy (blog)](https://claude.com/blog/the-advisor-strategy)
- [Advisor no Claude Code](https://code.claude.com/docs/en/advisor)
- [Subagentes](https://code.claude.com/docs/en/sub-agents)
- [Configuração de modelos](https://code.claude.com/docs/en/model-config)
- [Gerenciar custos](https://code.claude.com/docs/en/costs)
- [Prompt caching](https://code.claude.com/docs/en/prompt-caching)
- [Advisor tool na API](https://platform.claude.com/docs/en/agents-and-tools/tool-use/advisor-tool)

## ⚖️ Licença e aviso

Código e textos sob a [Licença MIT](LICENSE). Este é um projeto **independente e não oficial**, sem afiliação com a Anthropic. "Claude", "Sonnet", "Opus" e "Haiku" são marcas de seus respectivos titulares. Os arquivos em `Documentação de Uso/` são **resumos em português** das páginas oficiais, com link para cada fonte, e não substituem a documentação original.
