# Tombolo x Apple HIG

Pesquisa e aplicação das Human Interface Guidelines da Apple no mockup macOS (`apps/macos/mockup`), feitas por um pipeline de agentes em estágios. É uma cópia da pasta de trabalho local, atualizada até o fim do pipeline.

| Caminho | Conteúdo |
|---|---|
| `report/` | relatório (`RELATORIO-HIG.md` e `relatorio-hig.html`) e ledger de fontes |
| `BRIEF-audit.md`, `findings/` | brief e auditorias do mockup contra a HIG |
| `DESIGN-HIG.md` | spec das mudanças |
| `PROGRESS-HIG.md`, `VERIFY-HIG.md`, `HANDOFF-HIG.md` | progresso, verificação e entrega do estágio B |
| `review/` | revisões independentes (estágios C e D) |
| `shots/` | capturas de antes e depois e a prévia do redesign (as capturas de cada etapa, `shots/v-s*`, ficam fora) |
| `stages/`, `run.sh`, `resume-B.sh`, `STATUS.md` | prompts, scripts e diário da execução |
| `tools/` | crawler da HIG, auditoria, interação e capturas |

Ficaram de fora:

- `corpus/raw/`, `corpus/md/` e `corpus/rules.jsonl`: cópia do texto da HIG (© Apple Inc., todos os direitos reservados). `tools/hig_crawl.py` gera de novo a partir de developer.apple.com; `corpus/INDEX.md` e `corpus/pages.json` listam as páginas usadas.
- `logs/`: saída bruta da execução.

Caminhos absolutos da máquina local aparecem como `~`.
