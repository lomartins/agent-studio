# Auditoria HIG do Tombolo: brief compartilhado

## Objetivo
Comparar o protótipo do Tombolo com as Human Interface Guidelines da Apple (macOS 26, Liquid Glass) e listar o que deve mudar, com evidência. Cada auditor cobre um domínio (ver a tarefa). Somente leitura no repositório.

## O que é o Tombolo
App macOS de workspace para agentes de IA de código em projetos Kotlin Multiplatform; hoje é um protótipo HTML/CSS/JS que simula a janela do app nativo. Marca aprovada (nome Tombolo, mascote i Esquadro): não mexer em marca.
Tela principal, de cima para baixo e da esquerda para a direita: toolbar (semáforos, ícone + nome Tombolo, seletor de projeto, pílula de branch, pílula Kotlin, campo de busca/comandos Cmd+K, selo Demo, botão dividido Run, lua do modo escuro, globo de idioma, botão do inspector); trilho (rail) de 52 px com áreas (Chats, Docs, Bots; embaixo varinha, cubo, Ajustes); barra lateral com a lista de chats; área principal (transcrição, cards de build e timings, composer com modelo, permissões, branch, orçamento, Enviar); inspector à direita (abas Changes, pastas, lista, globo, telefone, painel); barra de status inferior (contexto, rodadas, gasto do dia, estado do agente, sha). 10 temas (studio-light, studio-dark, tokyo-night, nord, github-light e outros) e 4 idiomas (en, pt-BR, es, zh-CN).

## Arquivos
- Fonte: `~/research/agent-studio/apps/macos/mockup/src/` (styles.css, themes.css, js/{core,data,ui,views,areas,cards,chat}.js, i18n/*.json, brand/*.svg). O build `apps/macos/mockup/index.html` é gerado; não editar.
- Decisões de design vigentes: `~/research/agent-studio-v2/ui-v3/DESIGN.md`, `REQUIREMENTS.md`, `HANDOFF.md` (seção v3.1, F1 a F13).
- Prints atuais: `~/research/tombolo-hig/shots/before/*.png` (1440x900 em studio-light, studio-dark, pt-BR, tokyo-night, nord, github-light; 1180x800; 390x844) e `audit.json`. Interação: `shots/before/interact/` (99 de 99 checagens passam).
- Corpus HIG baixado hoje (2026-12-03) do JSON oficial da Apple: `~/research/tombolo-hig/corpus/md/<slug>.md` (179 páginas; `dev-*` é documentação de desenvolvedor sobre Liquid Glass), `corpus/rules.jsonl` (2431 regras: id, page, section, platform, rule, text, url com âncora), `corpus/INDEX.md` (slug, título, data da última mudança).
- Ferramentas: `~/research/agent-studio-v2/ui-v3/tools/shots.py` (prints + audit; `python3 shots.py OUTDIR [--prefs JSON] lang:theme:WxH ...`, leia a docstring), `cdp.py` (Chrome DevTools), `interact.py`. Prints extras vão em `~/research/tombolo-hig/shots/<dominio>/`.

## Restrições da Luisa que continuam valendo (DESIGN.md v3.1)
Uma ênfase de cor por tela; status sempre com ícone e texto; espaçamento em múltiplos de 4; tipos 12/13/14/16/18/20 px; pesos 400/500/600; contraste 7:1 texto principal, 5:1 secundário, 4.5:1 terciário, 3:1 ícones e bordas de controle; controles de 32 px no desktop e alvos de 44 px em 390 px; sem hero; modal só para a paleta de comandos (Cmd/Ctrl+K); sem preto ou branco puros; `:focus-visible` em tudo; `prefers-reduced-motion`. Layout: rail 52 | sidebar 280 (220 a 440) | main | inspector 360 (300 a 640); abaixo de 1180 px o inspector vira gaveta; abaixo de 720 px, barra de abas inferior.
Quando uma regra da Apple conflitar com uma dessas, registre o conflito e recomende um lado com motivo; não descarte a regra em silêncio.

## Decisão já tomada (padrão, reversível)
A moldura (toolbar, sidebar, barra de status) passa a seguir a aparência do sistema (claro ou escuro) com material no estilo Liquid Glass; os 10 temas pintam só a camada de conteúdo (transcrição, código, cards), como os temas de editor do Xcode. O visual antigo (tema pinta a janela toda) fica como opção em Ajustes. Considere isso nas recomendações.

## Como trabalhar
1. Leia as páginas do seu domínio em `corpus/md`: primeiro "Best practices" e "Platform considerations > macOS"; ignore regras só de iOS, watchOS, tvOS ou visionOS. Use `rules.jsonl` (filtre por page e platform em {all, macOS}) para não perder regras.
2. Leia o código e veja os prints do Tombolo antes de afirmar algo (use vision nos PNG). Toda afirmação sobre o protótipo cita evidência: arquivo:linha, seletor ou nome do print.
3. Para cada regra aplicável, classifique: OK, Parcial, Falta, Só nativo (não dá para demonstrar em HTML; vira spec do app nativo) ou Não se aplica.
4. Proponha mudança concreta: no protótipo (CSS/HTML/JS com valores) ou, para o app nativo, o componente ou API padrão (AppKit/SwiftUI).
5. Limite da web: SF Symbols e SF Pro não podem ser redistribuídos num repositório público. O protótipo usa ícones abertos e `font-family: -apple-system, BlinkMacSystemFont, system-ui, ...`. Para ícones, proponha o nome do SF Symbol equivalente (tabela "Standard icons" da página icons).
6. Não altere nada em `~/research/agent-studio` nem em `ui-v3`. Escreva só em `~/research/tombolo-hig/findings/` e `shots/<dominio>/`.

## Saída obrigatória
- `findings/<DOM>.md` em pt-BR, sem travessão longo (use ponto e vírgula ou reestruture). Cabeçalho com as páginas lidas e a data da última mudança de cada uma. Depois um bloco por achado:
  `### <DOM>-NN Título curto`, com: Regra (citação em inglês de até 25 palavras) + URL com âncora + id do rules.jsonl; Situação; Evidência; Mudança proposta; Prioridade (P0 = contraria regra central do macOS e é visível; P1; P2); Esforço (P/M/G); Conflito com DESIGN.md, se houver.
- `findings/<DOM>.json`: lista de objetos com id, titulo, regra, url, rule_id, situacao, evidencia, mudanca, prioridade, esforco, conflito.
- `findings/<DOM>-top.md`: até 60 linhas; as 15 mudanças mais importantes em ordem, 1 a 2 linhas cada, com o id do achado.
- Resposta final curta: os 3 caminhos, contagem por situação e por prioridade, e até 5 linhas de destaques.
