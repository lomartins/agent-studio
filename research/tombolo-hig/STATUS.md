# Tombolo x Apple HIG: estado do trabalho

Pedido (Luisa, 2026-12-03): investigar a HIG da Apple (macOS, toolbars, materials, Liquid Glass, icons, design principles, file management, full screen, Dock menus, navigation and search, presentation e mais), escrever relatório de UX/UI e aplicar no Tombolo. "esqueça o limite do claude".

## Decisões
- Pergunta de moldura ficou sem resposta (timeout). Padrão adotado, reversível: moldura segue a aparência do sistema com material tipo Liquid Glass; os 10 temas pintam só o conteúdo; o visual antigo vira opção em Ajustes.
- Publicação: sem resposta; não publicar nada sem ok explícito da Luisa. Trabalho em branch local `hig-macos` no repo agent-studio, sem push.

## Feito
1. Corpus: tools/hig_crawl.py baixou 179 páginas da HIG + 6 docs de Liquid Glass (JSON oficial) em corpus/md; 2431 regras em corpus/rules.jsonl; INDEX.md com data da última mudança.
2. Baseline: shots/before (8 prints + audit.json, 0 falhas); interact before 99/99.
3. Auditoria em 4 subagentes (deleg_07b14d3c): WIN, CMD, VIS, INT; brief em BRIEF-audit.md; saída em findings/<DOM>.md, .json, -top.md.
4. Etapa R (2026-12-03): report/RELATORIO-HIG.md (42 recomendações: 12 P0, 22 P1, 8 P2; 14 conflitos para a Luisa), relatorio-hig.html (785 KB, autocontido, cards em 390 px, 0 erros de console) e relatorio-hig-top.png; 132 fontes de 12 domínios (A 121, B 6, C 5); citecheck --min-sources 20 --min-domains 10 OK (242/242 frases citadas, também com --strict). Achado novo: a HIG atual já é a do macOS 27 (sidebar até as bordas, vidro mais opaco com controle do sistema); B deve seguir isso em vez da sidebar flutuante inset dos findings.

## Pipeline (lançado 2026-12-03 16:13; unit tombolo-hig, invocação 2dd2ae849f574c77bd04c9716a46ea42)
- run.sh: R relatório (Opus high, 300 turnos) -> B spec + aplicação (Opus max, 600) -> C revisão (Sonnet high) -> D correção (Opus max); até 3 revisões. Prompts em stages/ (COMMON.md tem decisões, regras e gates).
- Retomar: rodar de novo o comando de launch do run.sh (etapas com logs/<etapa>.done são puladas). Etapa que morreu no meio: antes, `echo "<session-id> <prompt>" > logs/<etapa>.resume`.
- Cota: semana em 84% no início; se acabar, a etapa falha e o run para com aviso; retomar depois de 2026-12-06 00:00.
- Watchers: proc_ab3bf7ffef48 (fim do R) e proc_38f1f8dfbc6b (fim do pipeline).
- tools/ é cópia de ui-v3/tools (REPO corrigido; lint cria .lint). Gates no baseline: contraste 10 temas, 1340 pares, 0 falhas; lint 0; shots ok.
- Padrões adotados: os 7 minors entram nesta rodada; o rail de 52 px segue a Apple (era escolha do builder, não item da Luisa); moldura no material do sistema, com o visual antigo como ajuste.
- Publicar: só com ok explícito da Luisa.
- R concluído 16:34 (rc=0). Conferido por mim: citecheck OK (242 afirmações, 132 fontes, 12 domínios); 0 travessões no md e no HTML; HTML sem recursos externos; topo ok na vision. 12 P0, 22 P1, 8 P2 (34 cabem no mockup; R30 e R31 só nativo).
- B iniciado 16:34:31, pid 174051; cmdline confirma claude-opus-5-5, --reasoning max, --max-turns 600. Semana em 85% no início do B.
- 18:05: B com ~323 de 600 iterações (sessão local-7a7a9342…). DESIGN-HIG.md e PROGRESS-HIG.md escritos às 17:13; desde então só leitura de código (~210 chamadas): mockup sem edição e sem commit. Semana em 87%.
- 19:02: B em 456 de 600 iterações. Único avanço desde 17:13: strings i18n (4 arquivos, +104 linhas cada, sem commit). Ritmo ~2,3 iterações/min; deve esgotar perto das 20:00 sem fechar o P0.
- Retomada automática (19:05): unit tombolo-hig-resume (resume-B.sh, invocação 8de78bf9…) espera a tombolo-hig parar. Se faltar HANDOFF-HIG.md, retoma uma vez a sessão local-7a7a9342…449f com stages/B-continue.md, sem flags de criação (o gateway mantém modelo, reasoning, yolo e max-turns da sessão e recusa flags diferentes com exit 2; gateway_chat.py:275), e depois roda o run.sh (pula R e B; segue C/D). Não usar logs/B.resume: o run() repassa -m/--provider/--reasoning/--max-turns. Watcher proc_26d0f31a5ac7 avisa quando a unit de retomada terminar.
- Backup no GitHub (19:46, pedido da Luisa "faz push de backup"): origin/hig-macos = 07148f0 (igual à main; o B não tinha commit) e origin/backup/hig-macos-wip = b625d9c (snapshot das strings i18n não commitadas, 4 arquivos, +416/-4, feito com índice temporário sem tocar na árvore do B). Repo público; gate de privacidade 0 hits; Pages só dispara na main (nenhum run novo). ~/research/tombolo-hig (19 MB, fora do git) não entrou: ofereci repo privado. Repetir o push da branch quando o pipeline terminar.
- Queda de energia às 20:16:41 (boot novo às 21:01). A B morreu no passo 2a sem commit; as edições do mockup sobreviveram (git fsck ok, JSON ok): i18n, core.js, ui.js, themes.css, hig.js novo, build-mockup.py, contrast.py. Backup atualizado às 22:34: origin/backup/hig-macos-wip = c1fd910 (+737/-24 contra a main; privacidade 0). 22:35: 1ª retomada recusada ("chat is paused", turno perdido na queda); 22:39: 2ª retomada OK (unit tombolo-hig-resume, invocação 3cd8a9ab…), B trabalhando com B-continue.md (P0 e handoff primeiro; P1/P2 só com a semana abaixo de 94%). Semana em 90% às 22:32. Watcher do fim da unit ativo.
- Decisões da Luisa (seção 5 do relatório; padrão recomendado já em uso): vidro quase opaco para manter 7:1; Run e Enviar com o mesmo acento (Enviar só com texto); teal só com acento Multicolor; manter ou tirar o override de aparência; marca fora do título da janela.

## Paralelo
- thought42 r7 (logo, opção B): W7.done existe; nota 7.6/10; board ~/labs/deep-thought-skill/logo-concepts/r7-board.png (vision: completo; ganchos e ponta do braço somem abaixo de 32 px; ponta quase encosta na boca). Rodadas 3 a 7 publicadas com o ok da Luisa ("pode publicar"): origin/main = f6e82df; imagem social reenviada (md5 572cf8d1…).
- Guard deep-thought-guard inativo; semana em 83% (reset 2026-12-06 00:00); Luisa dispensou o limite nesta tarefa.
- 7 minors da revisão 3: candidatos a entrar nesta rodada (contraste Tokyo Night/Nord, rótulos a11y em inglês, card Android cortado no print, botão-link sem hover, cores fixas, painéis parecidos, status só por cor no inspector).
