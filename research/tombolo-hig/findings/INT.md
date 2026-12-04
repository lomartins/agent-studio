# INT: controles, entrada, foco, acessibilidade, feedback e IA generativa

Auditoria do protótipo do Tombolo contra a HIG (macOS 26). Corpus baixado em 2026-12-03. Somente leitura no repositório.

## Páginas lidas e data da última mudança

- `inputs`: sem data no índice
- `pointing-devices`: October 28, 2026
- `gestures`: October 28, 2026
- `keyboards`: June 9, 2025
- `focus-and-selection`: October 24, 2023
- `selection-and-input`: sem data no índice
- `accessibility`: June 9, 2025
- `voiceover`: March 7, 2025
- `feedback`: sem data no índice
- `loading`: June 9, 2025
- `progress-indicators`: September 12, 2023
- `status`: sem data no índice
- `controls`: June 10, 2024
- `buttons`: December 16, 2025
- `toggles`: March 29, 2024
- `segmented-controls`: June 21, 2023
- `sliders`: June 21, 2023
- `steppers`: sem data no índice
- `text-fields`: June 5, 2023
- `text-views`: June 5, 2023
- `labels`: June 5, 2023
- `disclosure-controls`: sem data no índice
- `gauges`: September 23, 2022
- `charting-data`: September 23, 2022
- `charts`: September 23, 2022
- `generative-ai`: June 8, 2026
- `machine-learning`: June 8, 2026
- `privacy`: June 21, 2023
- `managing-accounts`: sem data no índice
- `entering-data`: June 21, 2023
- `designing-for-macos`: October 28, 2026
- `pop-up-buttons`: October 24, 2023
- `offering-help`: December 5, 2023
- `managing-notifications`: sem data no índice
- `notifications`: October 24, 2023
- `context-menus`: December 5, 2023
- `alerts`: February 2, 2024
- `typography`: December 16, 2025

Notas de método: alturas de controle do macOS 26 não constam no corpus (a tabela mini 28, small 32, regular 44, large 52, extra large 64 em buttons.md é de visionOS). Contrastes foram calculados a partir de themes.css (5 temas). Slider, steppers, text-views e labels foram lidos; charts (Swift Charts) e inputs são introdutórios e não geraram achados próprios. Situações: OK, Parcial, Falta, Só nativo, Não se aplica.

## Resumo

- Total: 55 achados
- Por situação: Falta 8, OK 14, Parcial 29, Só nativo 4
- Por prioridade: P0 3, P1 24, P2 28

## Achados

### INT-01 Botões usam a mão; no macOS só link usa

- **Regra:** "Prefer the system-provided pointer appearances for standard buttons and text-entry areas." (https://developer.apple.com/design/human-interface-guidelines/pointing-devices#Standard-pointers-and-effects, id pointing-devices:11)
- **Situação:** Falta
- **Evidência:** styles.css:18 `button{cursor:pointer}`; também .pal-o (:654) e summary (:133, :224). Nenhuma regra separa botão de link. A HIG manda usar a aparência de ponteiro do sistema para botões padrão e campos; a tabela de ponteiros reserva a mão (pointingHand) para conteúdo que é URL.
- **Mudança proposta:** Trocar para `button,summary,[role=tab],[role=menuitem],[role=switch],.pal-o{cursor:default}` e deixar `cursor:pointer` só em `a[href],.lnk` (links de arquivo:linha dentro da transcrição contam como link). Desabilitado: `cursor:default` (styles.css:19 usa `not-allowed`, que não existe no ponteiro do Mac fora de arrastar). App nativo: NSButton/SwiftUI Button já usam a seta; nada a fazer.
- **Prioridade:** P0
- **Esforço:** P

### INT-02 Cursor help em valores com fonte e ids de documento

- **Regra:** "Prefer the system-provided pointer appearances for standard buttons and text-entry areas." (https://developer.apple.com/design/human-interface-guidelines/pointing-devices#Standard-pointers-and-effects, id pointing-devices:11)
- **Situação:** Falta
- **Evidência:** styles.css:167 `[data-src]{cursor:help}` e :423 `.doc-id{cursor:help}`. O ponteiro de ajuda com interrogação não consta na tabela de ponteiros do macOS da HIG (seta, I-beam, mão, cruz, redimensionar, menu contextual, etc.).
- **Mudança proposta:** Usar `cursor:default` nos dois e manter o sublinhado pontilhado e o help tag como pista. Se quiser sinalizar que há detalhe, o help tag já cumpre.
- **Prioridade:** P2
- **Esforço:** P

### INT-03 Cursores dos divisores: bidirecional ok, falta o direcional nos limites

- **Regra:** "Prefer system-provided pointer effects for custom elements that behave like standard elements." (https://developer.apple.com/design/human-interface-guidelines/pointing-devices#Customizing-pointers, id pointing-devices:14)
- **Situação:** Parcial
- **Evidência:** styles.css:667 `.split{cursor:col-resize}` e :674 `body.dragging *{cursor:col-resize!important}`. ui.js:183-199 dá role=separator com aria-valuemin/max e teclado (ui.js:214-219). A tabela da HIG distingue resize left/right/left-right conforme o divisor possa mover só para um lado.
- **Mudança proposta:** No pointermove do divisor (ui.js ~204), quando a largura chegar a min ou max, trocar o cursor para `w-resize` ou `e-resize` (um sentido) em vez de `col-resize`. No app nativo: `NSCursor.columnResize(directions:)` no NSSplitView, que faz isso sozinho. O cursor de duplo clique para restaurar (ui.js:213) fica.
- **Prioridade:** P2
- **Esforço:** P

### INT-04 Estados de hover e controles revelados pelo ponteiro

- **Regra:** "Let people use the pointer to reveal and hide controls that automatically minimize or fade out." (https://developer.apple.com/design/human-interface-guidelines/pointing-devices#Best-practices, id pointing-devices:4)
- **Situação:** OK
- **Evidência:** Hover em quase tudo (.ib:57, .btn:149, .mi:632, .frow2:745), sem escala nem sombra em linhas (a HIG diz que escala não funciona em linha de tabela). `.crow .more` e `.turn .mact` aparecem em hover e em focus-within (styles.css:581-587, :687) e ficam sempre visíveis com `(hover:none) and (pointer:coarse)` (:583).
- **Mudança proposta:** Manter. Único ajuste: o hover do item selecionado (styles.css:22-24, anel interno) deve continuar mais fraco que o foco.
- **Prioridade:** P2
- **Esforço:** P

### INT-05 Help tags: atraso, texto e tooltip para texto truncado

- **Regra:** "In general, avoid repeating a control’s name in its tooltip." (https://developer.apple.com/design/human-interface-guidelines/offering-help#macOS-visionOS, id offering-help:13)
- **Situação:** Parcial
- **Evidência:** ui.js:114-133: tooltip após 400 ms no hover e também no foco de teclado, Esc fecha, `title` nativo migra para data-tip; #tip em styles.css:547 (12 px, max 280 px). O corpus não traz o atraso do sistema. Título de chat truncado (`.chat .tt`, styles.css:83-90) não tem data-tip com o título inteiro (js/chat.js:53); text-fields:10 pede tooltip de expansão para texto truncado.
- **Mudança proposta:** Subir o atraso para cerca de 800 a 1000 ms na primeira dica e 0 ms ao passar para um vizinho (comportamento observado do macOS; não está no corpus). Adicionar `data-tip` com o título completo nas linhas truncadas (`.chat`, `.fnm`, `.tt`). Limitar o texto a 60 a 75 caracteres e não repetir o nome do controle (offering-help). Nativo: `.help(...)` / `toolTip`; não fazer tooltip no foco do teclado (no macOS help tag é só do ponteiro).
- **Prioridade:** P2
- **Esforço:** P

### INT-06 Menu de contexto pelo clique secundário não existe

- **Regra:** "Be consistent when responding to mouse and trackpad gestures." (https://developer.apple.com/design/human-interface-guidelines/pointing-devices#Best-practices, id pointing-devices:1)
- **Situação:** Falta
- **Evidência:** Nenhum listener `contextmenu` em js/*.js nem em styles.css (grep vazio). Os menus de chat, mensagem e arquivo só abrem pelo botão ⋯ (`.crow .more`, styles.css:581; `data-menu=chat`, chat.js:165; MENUS em ui.js:52-100). A tabela da HIG para macOS: clique secundário revela menus contextuais; mouse e trackpad.
- **Mudança proposta:** Em ui.js, delegar `document.addEventListener('contextmenu', e => {const el=e.target.closest('[data-ctx]'); if(!el) return; e.preventDefault(); openMenu(el, 'pointer', {x:e.clientX,y:e.clientY});})` e marcar `.crow`, `.turn`, `.frow2`, `.tdir` com `data-ctx` apontando para o mesmo MENUS que o ⋯ usa (context-menus:4: tudo no menu contextual também está na interface principal). Ctrl+clique já gera `contextmenu` no Chrome/Safari do Mac. Nativo: `.contextMenu {}` (SwiftUI) ou `menu(for:)` (AppKit).
- **Prioridade:** P0
- **Esforço:** M

### INT-07 Toque no Mac: o tamanho do controle muda por largura, não por entrada

- **Regra:** "Make tap targets bigger, not the controls themselves." (https://developer.apple.com/design/human-interface-guidelines/gestures#macOS, id gestures:11)
- **Situação:** Parcial
- **Evidência:** styles.css:955 (dentro de @media max-width:719px) `.ib,.ibtn,.mact button,.stepper button{width:44px;height:44px}`. Em 1440 px com tela de toque os alvos continuam com 24 a 32 px (`.ctxm` 24, `.chip` 24, `.ib` 32, `.stepper button` 30: styles.css:56, 161, 441, 827). A página gestures (28 de outubro de 2026) manda manter layout e tamanho dos elementos e aumentar só o alvo de toque; designing-for-macos repete.
- **Mudança proposta:** Para `@media (pointer:coarse) and (min-width:720px)`: manter tamanho visual e densidade, e estender a área de clique com `::before{content:'';position:absolute;inset:-6px}` (alvo de 44 px mínimo) em `.ib,.btn,.chip,.ctxm,.sbot,.seg button,.stepper button,.tree button`; garantir `position:relative`. Não mudar `min-height`. Nos 390 px o 44 px visual continua valendo (é layout de telefone, não Mac). Nativo: usar controles padrão do AppKit, que já ampliam o alvo.
- **Prioridade:** P1
- **Esforço:** M
- **Conflito com DESIGN.md:** Conflito parcial: DESIGN.md pede alvos de 44 px em 390 px. Mantém-se; a regra Apple só se aplica à janela de Mac (>= 720 px). Recomendo os dois lados.

### INT-08 Controles expansíveis ao toque (stepper, slider, segmentado)

- **Regra:** "Consider providing expandable controls." (https://developer.apple.com/design/human-interface-guidelines/gestures#macOS, id gestures:12)
- **Situação:** Só nativo
- **Evidência:** O stepper de orçamento é .stepper (styles.css:440) com botões de 30 px (views.js:210). A HIG diz que steppers, sliders e dials do sistema ganham a variante expandida automaticamente.
- **Mudança proposta:** Spec nativa: usar NSStepper/Stepper e Slider padrão; não recriar. No protótipo, nada além do item 7.
- **Prioridade:** P2
- **Esforço:** P

### INT-09 Toque não é o único caminho; sempre há teclado e ponteiro

- **Regra:** "Don’t use touch as the only way to access controls or features." (https://developer.apple.com/design/human-interface-guidelines/gestures#macOS, id gestures:13)
- **Situação:** OK
- **Evidência:** Tudo que o toque faz tem botão ou menu; ações reveladas por hover têm foco e `pointer:coarse` (styles.css:583). Tabs aceitam setas (areas.js:266-274); menus, setas e Esc (ui.js:354-373); divisores aceitam teclado (ui.js:214-219).
- **Mudança proposta:** Manter. Quando adicionar o clique secundário (INT-06), manter o ⋯ como equivalente para toque.
- **Prioridade:** P2
- **Esforço:** P

### INT-10 Anel de foco próprio em vez do halo do sistema

- **Regra:** "Rely on system-provided focus effects." (https://developer.apple.com/design/human-interface-guidelines/focus-and-selection#Best-practices, id focus-and-selection:1)
- **Situação:** Parcial
- **Evidência:** styles.css:21 `:focus-visible{outline:2px solid var(--focus);outline-offset:2px}`; campos: .inbox:focus-within halo de 3 px (:303), .search 1 px (:571), .inp 2 px (:462), .mi inset (:633). Cor `--focus` muda por tema. A HIG pede confiar nos efeitos de foco do sistema; no Mac o anel é um halo na cor de destaque do sistema.
- **Mudança proposta:** No protótipo: padronizar um só estilo `outline:3px solid color-mix(in srgb,var(--sys-accent) 55%,transparent);outline-offset:1px;border-radius:inherit` para botões, campos e abas; `--sys-accent` vem da cor de destaque do sistema (hoje o tema). Com a moldura seguindo o sistema, o anel deve usar a cor de destaque do sistema, não a do tema de conteúdo. Nativo: não desenhar; NSView.focusRingType padrão.
- **Prioridade:** P1
- **Esforço:** P

### INT-11 Lista usa anel em vez de destaque de linha

- **Regra:** "In general, use a focus ring for a text or search field, but use a highlight in a list or collection." (https://developer.apple.com/design/human-interface-guidelines/focus-and-selection#Best-practices, id focus-and-selection:5)
- **Situação:** Parcial
- **Evidência:** Listas de chats (.chat), árvore (.tree button) e arquivos (.frow2) recebem o `:focus-visible` genérico (styles.css:21): anel de 2 px em volta da linha. Só os menus (.mi, :633) usam destaque inset. A HIG: anel para campo de texto ou busca, destaque para lista ou coleção.
- **Mudança proposta:** `.chat:focus-visible,.tree button:focus-visible,.frow2:focus-visible,.fhits button:focus-visible{outline:none;background:var(--sel-bg);color:var(--sel-fg)}` usando os tokens do item 12. Campos e botões ficam com o halo.
- **Prioridade:** P1
- **Esforço:** P

### INT-12 Seleção sem estado ativo, em foco e inativo

- **Regra:** "Indicate focus using visual appearances that are consistent with the platform." (https://developer.apple.com/design/human-interface-guidelines/focus-and-selection#Best-practices, id focus-and-selection:4)
- **Situação:** Falta
- **Evidência:** Print pt-BR-studio-light-1440.png: a conversa selecionada é um cinza-esverdeado neutro (`.chat[aria-current=true]{background:var(--side-hi)}`, styles.css:84), igual com ou sem foco e sem janela inativa; `.rail`, `.tabs` e `.bot.cur` também. A HIG: lista com foco = fundo na cor de destaque com texto branco; sem foco = cinza padrão.
- **Mudança proposta:** Tokens `--sel-bg-focus:var(--accent)`, `--sel-fg-focus:#fff` (usar `--on-accent` do tema, sem branco puro), `--sel-bg-blur:var(--side-hi)`. CSS: `.chat[aria-current=true]{background:var(--sel-bg-blur)}` e `.side:focus-within .chat[aria-current=true]{background:var(--sel-bg-focus);color:var(--sel-fg-focus)}` e `body.win-inactive .chat[aria-current=true]{background:var(--sel-bg-blur);color:inherit}`. Nativo: NSTableView/List com seleção do sistema.
- **Prioridade:** P0
- **Esforço:** M
- **Conflito com DESIGN.md:** Conflito com 'uma ênfase de cor por tela'. Recomendo seguir a Apple na seleção com foco: é a mesma cor de destaque do sistema, não uma segunda cor; as demais ênfases (Enviar, status) já são neutras ou semânticas. Sem foco volta ao cinza.

### INT-13 Simular janela inativa no protótipo

- **Regra:** "Indicate focus using visual appearances that are consistent with the platform." (https://developer.apple.com/design/human-interface-guidelines/focus-and-selection#Best-practices, id focus-and-selection:4)
- **Situação:** Falta
- **Evidência:** Nenhum `blur`/`focus` de janela nem `visibilitychange` em js/*.js (grep vazio). Semáforos, toolbar e seleção ficam iguais com a janela inativa; no macOS a moldura clareia, os semáforos viram cinza, o título perde peso e a seleção vira cinza.
- **Mudança proposta:** Em core.js: `const setAct=a=>document.body.classList.toggle('win-inactive',!a); addEventListener('blur',()=>setAct(false)); addEventListener('focus',()=>setAct(true)); setAct(document.hasFocus());`. CSS: `.win-inactive .traffic i{background:var(--line-2)}` (semáforos cinza), `.win-inactive .top,.win-inactive .side,.win-inactive .bar{opacity:.72}` (ou material mais plano), `.win-inactive .chat[aria-current=true]{background:var(--sel-bg-blur)}`, `.win-inactive :focus-visible{outline-color:var(--ink-3)}`. Para os prints: `document.body.classList.add('win-inactive')` em shots.py (`--prefs`) e uma checagem em interact.py. Cuidado: abrir um menu do protótipo não deve inativar a janela.
- **Prioridade:** P1
- **Esforço:** M

### INT-14 Tab percorre cada linha; falta grupo de foco com setas

- **Regra:** "Support Full Keyboard Access when possible." (https://developer.apple.com/design/human-interface-guidelines/keyboards#Best-practices, id keyboards:1)
- **Situação:** Parcial
- **Evidência:** Tabs (areas.js:29-31, :266-274) e radiogroup (views.js:363) usam roving tabindex e setas. Mas as linhas de chat, a árvore de arquivos e a lista de arquivos alterados são botões comuns: cada um é uma parada de Tab (js/chat.js:53; areas.js:48, :77). O interruptor é `<span role=switch tabindex=0>` (areas.js:147). Sem ordem declarada; a ordem do DOM é toolbar, rail, sidebar, main, inspector (shell.html). Com Full Keyboard Access ligado, o Tab chega em tudo, mas listas devem andar por setas.
- **Mudança proposta:** Ordem de Tab alvo: toolbar (Cmd+K primeiro), sidebar (1 parada, setas entre chats), transcrição (cartões de ação), composer (campo, depois tira de controles), inspector (aba ativa, depois lista), barra de status. Implementar roving tabindex em `.chatlist`, `.tree` e `.flist` (setas cima/baixo, Home/End, Enter abre, Espaço seleciona). Trocar o span do interruptor por `<button role=switch aria-checked>` com Espaço. Teste: ligar Full Keyboard Access (Ctrl+F1, ou Ajustes do Sistema, Acessibilidade, Teclado) e percorrer sem mouse. Nativo: AppKit entrega isso com NSTableView e `NSView.focusRingType`.
- **Prioridade:** P1
- **Esforço:** M

### INT-15 Foco não é movido sem a pessoa agir

- **Regra:** "Avoid changing focus without people’s interaction." (https://developer.apple.com/design/human-interface-guidelines/focus-and-selection#Best-practices, id focus-and-selection:2)
- **Situação:** OK
- **Evidência:** Os `.focus()` do protótipo respondem a ação: renomear (chat.js:72), editar e reenviar (ui.js:249), abrir paleta (ui.js:305) e fechar menu devolve ao disparador (ui.js:96). O cartão de aprovação tem tabindex=-1 (cards.js:97) mas não rouba foco.
- **Mudança proposta:** Manter. Ao chegar aprovação enquanto a pessoa digita, avisar por região viva (item de VoiceOver) e notificação, nunca mover foco.
- **Prioridade:** P2
- **Esforço:** P

### INT-16 Botão padrão: dois primários na mesma vista e Return sem ligação

- **Regra:** "Assign the primary role to the button people are most likely to choose." (https://developer.apple.com/design/human-interface-guidelines/buttons#Role, id buttons:16)
- **Situação:** Parcial
- **Evidência:** `.btn.primary` em Enviar (chat.js:197-199), em 'Permitir uma vez' (cards.js:102), em 'Tentar de novo' (cards.js:192), e Y/N como atalho (cards.js:102). Com aprovação pendente há dois primários na vista (Enviar e Permitir). Return só envia no campo (chat.js:214); não ativa o botão padrão. A HIG: papel primário no botão mais provável, responde a Return; estilo, não tamanho, diferencia.
- **Mudança proposta:** Regra: um `.btn.primary` por vista. Enquanto houver cartão de aprovação pendente, rebaixar Enviar para `.btn` e marcar 'Permitir uma vez' como padrão (Return com foco fora do campo). Tirar as letras Y/N soltas (conflito com digitação; outro auditor cobre atalhos) ou exigir foco no cartão. Nativo: `.keyboardShortcut(.defaultAction)` / `keyEquivalent = "\r"` no NSButton e `buttonStyle(.borderedProminent)`.
- **Prioridade:** P1
- **Esforço:** P

### INT-17 'Permitir uma vez' como botão primário em ação com efeito

- **Regra:** "Don’t assign the primary role to a button that performs a destructive action, even if that action is the most likely choice." (https://developer.apple.com/design/human-interface-guidelines/buttons#Role, id buttons:17)
- **Situação:** Parcial
- **Evidência:** cards.js:102: Negar, Permitir uma vez (primary), Permitir sempre, ordem Negar à esquerda. A HIG: não dar papel primário a ação destrutiva, mesmo se for a mais provável. O comando pode ser destrutivo (rm, push) e o cartão não mede isso.
- **Mudança proposta:** Se o padrão do comando for destrutivo (lista curta: rm, git push --force, drop, delete), sem botão primário e Negar com Esc como cancel; senão, 'Permitir uma vez' primário. 'Permitir sempre' com reticências quando abre uma regra a confirmar e rótulo que mostra o padrão. Nativo: NSAlert/`.confirmationDialog` com `role: .destructive` e `.cancel`.
- **Prioridade:** P1
- **Esforço:** P

### INT-18 Alturas de controle inconsistentes (24, 28, 30, 32) e sem referência macOS no corpus

- **Regra:** "Offer sufficiently sized controls." (https://developer.apple.com/design/human-interface-guidelines/accessibility#Mobility, id accessibility:18)
- **Situação:** Parcial
- **Evidência:** 30 px: .runb (styles.css:59), .cmdk (:556), .runt (:561), .stepper button (:441); 32 px: .btn (:148), .btn.sm (:155, igual ao regular), .search (:567), .ib (:56), .newchat (:79); 24 px: .ctxm/.sbot (:827), .chip (:161); .seg button ≈ 28 (padding 4 px, 13 px). O comentário de styles.css:910 diz 'one toolbar height' mas Run e Cmd+K têm 30. A página buttons só traz a escala mini 28, small 32, regular 44, large 52, extra large 64 pt, e ela vale para visionOS (buttons.md:162). O corpus não traz alturas de controle do macOS 26.
- **Mudança proposta:** Não usar essa tabela como referência de Mac. Protótipo: unificar a toolbar e os controles de linha em 32 px (30 vira 32) e declarar `.btn.sm` como 28 px de verdade (ou apagar). Controles da barra de status ficam em 24 px por serem mini. Spec nativa: `controlSize` do AppKit (mini, small, regular, large, extraLarge) e `.controlSize(_:)` do SwiftUI; escolher regular na toolbar e small/mini nos painéis densos, deixando o sistema dar a altura. Os 32 px do Tombolo são uma aproximação do regular e coincidem só por acaso com o 'small' do visionOS.
- **Prioridade:** P1
- **Esforço:** P

### INT-19 Botões de toolbar e status bar como itens padrão

- **Regra:** "Use an image button in a view, not in the window frame." (https://developer.apple.com/design/human-interface-guidelines/buttons#Image-buttons, id buttons:31)
- **Situação:** Só nativo
- **Evidência:** Toolbar: `.ib` e `.runb` (styles.css:56-61); status bar: `.ctxm` e `.sbot` clicáveis (styles.css:827; views.js:52). A HIG de buttons: botão de imagem, de ajuda e quadrado ficam na vista, não na moldura; na toolbar usar toolbar item.
- **Mudança proposta:** Spec nativa: toolbar com NSToolbarItem/`ToolbarItem` (já ganham vidro e agrupamento em 26); botão dividido Run como NSToolbarItemGroup ou menu com ação primária; itens da barra de status viram NSButton sem borda ou ficam como texto com menu. Sem mudança no HTML.
- **Prioridade:** P2
- **Esforço:** M

### INT-20 Interruptor x caixa de seleção: hierarquia plugin e skills

- **Regra:** "Use a checkbox instead of a switch if you need to present a hierarchy of settings." (https://developer.apple.com/design/human-interface-guidelines/toggles#Checkboxes, id toggles:12)
- **Situação:** Parcial
- **Evidência:** Interruptores (.sw 34x20, styles.css:339; areas.js:147) em Ajustes (orçamento, views.js:209) e nas listas de plugins, skills e MCP (areas.js:150-155, :250 `plugtog` liga e desliga as skills filhas). Não há checkbox em lugar nenhum. A HIG: interruptor para ênfase, em corpo de janela, não em toolbar (ok); checkbox quando há hierarquia de configurações; não trocar checkbox por interruptor; interruptor mini em linha de formulário.
- **Mudança proposta:** Plugin com skills filhas vira checkbox com estado misto (traço) e skills com checkbox recuados; interruptor continua para 'Orçamento por execução' e para os ativadores de bloco inteiro (Plugins, MCP). Para linhas de formulário, interruptor mini (altura ≈ controles de 28 px). CSS do checkbox: 16 px, borda `--ctl` (3:1), `[aria-checked=mixed]` com traço. Nativo: `Toggle` com `.toggleStyle(.checkbox)` e `.switch`.
- **Prioridade:** P1
- **Esforço:** M

### INT-21 Rótulo e descrição do interruptor

- **Regra:** "Clearly identify the setting, view, or content the toggle affects." (https://developer.apple.com/design/human-interface-guidelines/toggles#Best-practices, id toggles:2)
- **Situação:** OK
- **Evidência:** .toggle (styles.css:337-338) tem rótulo de 13 px e `small` de 12 px com descrição; aria-label e role=switch nos .sw (areas.js:147). Estado ligado muda cor e posição (styles.css:341-342).
- **Mudança proposta:** Manter. Só garantir o contraste da trilha desligada (INT-33).
- **Prioridade:** P2
- **Esforço:** P

### INT-22 Controle segmentado: peso 550, quebra de linha e uso como abas

- **Regra:** "Limit the number of segments in a control." (https://developer.apple.com/design/human-interface-guidelines/segmented-controls#Best-practices, id segmented-controls:4)
- **Situação:** Parcial
- **Evidência:** .seg (styles.css:343-346): `font-weight:550` fora de 400/500/600 do DESIGN; `.cap .seg{flex-wrap:wrap}` (:352) permite segmentos em duas linhas; abas do inspector são ícones com role=tab (areas.js:29-31), as da área Agent usam texto. A HIG: poucos segmentos, mesmo tamanho; tab view na janela principal, segmentado na toolbar ou inspector; tooltip por segmento; texto ou imagem, não mistura.
- **Mudança proposta:** `font-weight:500`; remover `flex-wrap` e limitar a 5 segmentos (mais que isso vira pop-up); largura igual por `flex:1 1 0`. Abas do inspector: manter segmentado de ícones com tooltip (já tem data-tip). Abas da área principal ('Agent') devem parecer tab view (caixa com abas), não pílula. Nativo: `Picker(.segmented)` no inspector e `TabView` no conteúdo.
- **Prioridade:** P2
- **Esforço:** P

### INT-23 Seletores de modelo, permissão e branch: pop-up ou pull-down

- **Regra:** "Give people a way to predict a pop-up button’s options without opening it." (https://developer.apple.com/design/human-interface-guidelines/pop-up-buttons#Best-practices, id pop-up-buttons:3)
- **Situação:** Parcial
- **Evidência:** menuTrig (ui.js:54-60) gera `.sbtn.mtrig` com rótulo, valor atual em negrito e chevron (chat.js:201-205): bom, prevê o valor sem abrir. Mas a lista de branches mistura opções exclusivas com a ação 'Nova branch' (chat.js:235), o que é pull-down; modelo e permissão são pop-up de verdade (menuitemradio, ui.js:78).
- **Mudança proposta:** Modelo e permissão: pop-up button (NSPopUpButton/`Picker(.menu)`), com a seleção marcada e o valor no rótulo. Branch: pull-down (`Menu`) com a ação 'Nova branch' separada. Visual no protótipo: pop-up com duplo chevron (⌃⌄) e pull-down com um só.
- **Prioridade:** P2
- **Esforço:** P

### INT-24 Campo de texto do composer

- **Regra:** "Keep text legible." (https://developer.apple.com/design/human-interface-guidelines/text-views#Best-practices, id text-views:2)
- **Situação:** Parcial
- **Evidência:** textarea 14 px com `min-height:44px`, `max-height:160px`, `rows=2`, `resize:none` (styles.css:304; chat.js:200); placeholder (`phAsk`) e rótulo oculto (`inputLabel`) bons; halo de 3 px no foco (styles.css:303). A HIG: texto legível, selecionável, hint no campo. Não há arrastar e soltar nem colar de arquivos ou imagens (grep de drop/paste vazio) e o texto digitado perde o desfazer ao `refreshComposer` (chat.js:216 troca outerHTML).
- **Mudança proposta:** Manter a altura automática até 160 px com `field-sizing:content`. Aceitar colar e soltar arquivo ou imagem (entering-data:6) e mostrar como chips acima do campo, com botão para tirar. Preservar histórico de desfazer (não recriar o textarea). Nativo: NSTextView com `isRichText=false`, Writing Tools e correção ortográfica do sistema.
- **Prioridade:** P1
- **Esforço:** M

### INT-25 Validação e campos seguros

- **Regra:** "Use a secure text-entry field when appropriate." (https://developer.apple.com/design/human-interface-guidelines/entering-data#Best-practices, id entering-data:3)
- **Situação:** OK
- **Evidência:** Chaves de API: `type=password`, `autocomplete=off`, nota sobre Keychain (views.js:215; en.json keysNote). Regras: `novalidate`, `aria-invalid`, mensagem de erro e foco no campo (areas.js:157, :166). Busca: `type=search` (areas.js:61).
- **Mudança proposta:** Manter. No nativo usar NSSecureTextField e validar enquanto digita (entering-data:7), com NumberFormatter para o orçamento.
- **Prioridade:** P2
- **Esforço:** P

### INT-26 Disclosure: skills run-both e itens recolhíveis

- **Regra:** "Provide a descriptive label when using a disclosure triangle." (https://developer.apple.com/design/human-interface-guidelines/disclosure-controls#Disclosure-triangles, id disclosure-controls:2)
- **Situação:** OK
- **Evidência:** `<details>/<summary>` com chevron e rótulo descritivo: skills aplicadas (cards.js:54, styles.css:133-138), raciocínio (chat.js:110, styles.css:692), ferramenta (cards.js:74), primeiro erro (cards.js:176). O resumo é o botão e o expandido fica junto do conteúdo. Padrão de nome dado pelo conteúdo ('skills run-both').
- **Mudança proposta:** Manter. Trocar o chevron por SF Symbol `chevron.right` que gira 90 graus (`disclosuregroup` do SwiftUI) e animar só se `prefers-reduced-motion` não estiver ativo (já está).
- **Prioridade:** P2
- **Esforço:** P

### INT-27 Orçamento por execução: stepper de 0,50 em 0,50 até 50

- **Regra:** "Consider pairing a stepper with a text field when large value changes are likely." (https://developer.apple.com/design/human-interface-guidelines/steppers#Best-practices, id steppers:2)
- **Situação:** Parcial
- **Evidência:** views.js:210 e :305: `.stepper` com − e + (30 px) e `<output>` estático; faixa 0,5 a 50 em passos de 0,5 = até 99 cliques. Não há campo editável. A HIG: parear stepper com campo de texto quando as mudanças são grandes; Shift-clique para mudar rápido; slider com campo e stepper quando o intervalo importa.
- **Mudança proposta:** Campo de texto numérico editável (formatador de moeda) + stepper, `Shift` multiplica o passo por 10 (`bstep` em views.js:305 lê `e.shiftKey`). Exibir limites '0,50 a 50,00' no rótulo. Slider só se quiser mostrar o impacto em tokens; não é necessário. Nativo: `TextField(value:format:.currency)` + `Stepper`.
- **Prioridade:** P1
- **Esforço:** P

### INT-28 Medidor de contexto mostra composição, não capacidade

- **Regra:** "Write succinct labels that describe the current value and both endpoints of the range." (https://developer.apple.com/design/human-interface-guidelines/gauges#Best-practices, id gauges:1)
- **Situação:** Parcial
- **Evidência:** styles.css:830-832 `.meter` 56x8 px com três faixas (base, instruções, skills) e `aria-hidden`; botão com aria-label e número '14k' (areas.js:195-201). Print: sem limite, sem percentual e sem mudança de cor perto do teto. A HIG pede rótulo com valor atual e as duas pontas; no macOS o equivalente é o level indicator de capacidade, que muda de cor em faixas.
- **Mudança proposta:** Mostrar `14k de 200k` (limite do modelo) e usar um indicador de capacidade contínuo (largura 56 px, 8 px) com faixas: normal até 70%, atenção 70 a 90 (âmbar) e crítico acima de 90 (vermelho), sempre com ícone e texto no popover ('Contexto quase cheio'). A composição por parte vai para o popover. `role=meter aria-valuenow/min/max`. Nativo: NSLevelIndicator (`.continuousCapacity`, warning e critical values) ou `Gauge`.
- **Prioridade:** P1
- **Esforço:** M

### INT-29 Tabela de tempos de build: barra com alternativa textual

- **Regra:** "Make every chart in your app accessible." (https://developer.apple.com/design/human-interface-guidelines/charting-data#Best-practices, id charting-data:3)
- **Situação:** OK
- **Evidência:** cards.js:176-178: `.pbar` é `aria-hidden` e acompanha `<ol class=phases aria-label>` com nome, tempo e total, mais nota do que foi medido; asterisco com fonte (core.js:62). Print mostra 5 fases e total 'cerca de 32 s*'. charting-data: acessível, simples, texto descritivo.
- **Mudança proposta:** Manter. Pequeno ajuste: o valor com asterisco depende de tooltip (`title`/data-tip) para dizer 'estimativa'; repetir 'estimado' em texto visível na linha do total.
- **Prioridade:** P2
- **Esforço:** P

### INT-30 Estados do agente: ícone e texto presentes; âmbar com dois sentidos

- **Regra:** "Consider integrating status feedback into your interface." (https://developer.apple.com/design/human-interface-guidelines/feedback#Best-practices, id feedback:2)
- **Situação:** Parcial
- **Evidência:** Lista de chats: aguardando aprovação (escudo âmbar + texto em negrito), precisa de você, concluído, parado (stop vermelho), respondido (print pt-BR-studio-light-1440.png; styles.css:88-95). Barra de status: 'Agente esperando · 4 bots ativos' sem cor (views.js:52). O selo Demo usa o mesmo âmbar do 'aguardando aprovação' (`.demo` styles.css:55 e `.badge.approval` :91).
- **Mudança proposta:** Manter ícone + texto. Separar os sentidos: Demo em cinza neutro com ícone de frasco (`testtube.2`), reservando âmbar para 'precisa de você'. Na barra de status, usar o mesmo ícone e texto dos estados da lista (rodando, esperando aprovação, erro, concluído).
- **Prioridade:** P1
- **Esforço:** P
- **Conflito com DESIGN.md:** Toca 'uma ênfase de cor por tela': Demo em neutro reduz o número de âmbares e respeita a regra.

### INT-31 Progresso: determinado onde há total, spinner nativo onde não há

- **Regra:** "When possible, use a determinate progress indicator." (https://developer.apple.com/design/human-interface-guidelines/progress-indicators#Best-practices, id progress-indicators:1)
- **Situação:** Parcial
- **Evidência:** Rodadas 14 de 80 na barra de status (determinado, bom); fases de build em barra segmentada (cards.js:178). Indeterminado: três pontos animados `.typing` com o rótulo 'Working/Trabalhando' (styles.css:123-125; chat.js:151). A HIG: preferir determinado; spinner para operação em segundo plano; não rotular um spinner girando; manter em movimento e permitir parar.
- **Mudança proposta:** Trocar os três pontos por spinner circular (anel 16 px, `@keyframes spin`, mesmo gate de reduzir movimento) e deixar o texto 'Trabalhando' só como `aria-label`/status bar, não ao lado; com movimento reduzido, mostrar o anel estático e o texto visível (progress:3 pede movimento, reduzir movimento tem precedência). Parar já existe (chat.js:197); acrescentar o efeito no rótulo ('Parar e manter as mudanças já feitas'). Nativo: NSProgressIndicator circular.
- **Prioridade:** P2
- **Esforço:** P

### INT-32 Falhas e bloqueios viram toast que some em 2,6 s

- **Regra:** "Use alerts to deliver critical - and ideally actionable - information." (https://developer.apple.com/design/human-interface-guidelines/feedback#Best-practices, id feedback:3)
- **Situação:** Parcial
- **Evidência:** core.js:113-119: `toast()` com role=status e `setTimeout(...,2600)`; é usado para erros e bloqueios (`copyFail`, `taskBusy`, `sendBlocked` em chat.js:252, `retryBusy` em ui.js:250). Os cartões de erro de verdade são persistentes (fail-c, cards.js:189; chat.js:143) e o envio bloqueado também mostra texto fixo no hint (chat.js:208), o que é bom. Time-boxed: accessibility:28.
- **Mudança proposta:** Toast só para confirmações de sucesso e neutras. Erro e bloqueio: mensagem persistente junto do controle (`aria-describedby`) ou alerta com ação. Toast com ação (Desfazer, ui.js:275) fica aberto enquanto houver foco/hover e por pelo menos 6 s. Nativo: NSAlert/sheet para crítico e acionável; sem toast.
- **Prioridade:** P1
- **Esforço:** P

### INT-33 Confirmação de perda de dados com desfazer

- **Regra:** "Warn people when they initiate a task that can cause data loss that’s unexpected and irreversible." (https://developer.apple.com/design/human-interface-guidelines/feedback#Best-practices, id feedback:4)
- **Situação:** OK
- **Evidência:** Reverter e restaurar usam `toastUndo` (ui.js:275) e o ponto de restauração lista o que será perdido (chat.js:121 `.lost`). Reverter tudo é vermelho com ícone de desfazer (print, inspector). alerts:3: sem alerta para ação desfazível.
- **Mudança proposta:** Manter. Garantir que 'Reverter tudo' em mais de N arquivos peça confirmação com contagem quando não houver desfazer.
- **Prioridade:** P2
- **Esforço:** P

### INT-34 Notificações do sistema: o que sai do app

- **Regra:** "Build trust by accurately representing the urgency of each notification." (https://developer.apple.com/design/human-interface-guidelines/managing-notifications#Best-practices, id managing-notifications:1)
- **Situação:** Só nativo
- **Evidência:** O protótipo só tem toast e canais de bot (slack, email, telegram em data.js:134-139). Não há spec do que vira notificação do sistema.
- **Mudança proposta:** Spec nativa (UserNotifications): (1) 'Aguardando aprovação' = interruptiva (`.active`; `timeSensitive` só com o timeout do hook em jogo), ações Negar e 'Abrir', sem ação destrutiva (notifications:14), sem trecho do comando no preview (notifications:6); (2) 'Execução concluída' e 'Parada por orçamento' = passiva/ativa, uma por execução, agrupadas por `threadIdentifier`; (3) erro de build = ativa, nunca só badge; (4) nada para progresso, e nenhuma para chat em primeiro plano (notifications:5). Pedir permissão na primeira vez que a pessoa ativa um bot ou sai da janela com execução em curso, não ao abrir (privacy:6). Ajustes do app com a lista (managing-notifications:5).
- **Prioridade:** P1
- **Esforço:** M

### INT-35 Rótulos de VoiceOver em inglês nos outros idiomas

- **Regra:** "Provide alternative labels for all key interface elements." (https://developer.apple.com/design/human-interface-guidelines/voiceover#Descriptions, id voiceover:1)
- **Situação:** Falta
- **Evidência:** shell.html:17 `<nav class=rail aria-label="Sections">`, fixo em inglês nos 4 idiomas; cards.js:134 `aria-label="${f ? 'favorite' : 'not favorite'}"` na estrela do app de exemplo, também fixo. cards.js:127-129 ('No favorites on this day', 'Schedule', 'Favorites', 'All') é o conteúdo do app demo e pode ficar em inglês, mas o aria-label da estrela não. (revisão 3).
- **Mudança proposta:** Criar chaves `railLbl` e `starOn/starOff` nos 4 JSON em i18n/ e trocar por `t()`; pt-BR: 'Áreas' e 'favorito'/'não favorito'. Acrescentar uma checagem no interact.py: nenhum `aria-label`/`title` literal fora de `t()` (regex em shell.html e js/*.js).
- **Prioridade:** P1
- **Esforço:** P

### INT-36 Status só por cor no inspector (ponto de 8 px sem texto)

- **Regra:** "Convey information with more than color alone." (https://developer.apple.com/design/human-interface-guidelines/accessibility#Vision, id accessibility:9)
- **Situação:** Parcial
- **Evidência:** styles.css:749-752 `.fst.pending` é um círculo de 8 px âmbar com `role=img aria-label` (areas.js:48); o texto só aparece no tooltip e para leitor de tela. Os outros estados têm texto (`kept`, `reverted`). O cabeçalho 'Para revisar' ajuda, mas a linha em si só tem cor (achado da revisão 3).
- **Mudança proposta:** Mostrar o estado como ícone + texto também para 'pendente': `circle.dotted` + 'Revisar' em 12 px `--ink-2`, ou, se faltar espaço, o ponto com forma diferente dos demais (anel vazio = pendente, check = mantido, seta curva = revertido) e texto visível a partir de 360 px de inspector. Contraste do ícone ≥ 3:1 contra a linha.
- **Prioridade:** P1
- **Esforço:** P
- **Conflito com DESIGN.md:** Viola a regra interna 'status sempre com ícone e texto' (o comentário de styles.css:750 registra a exceção). Recomendo seguir a regra interna e a da Apple.

### INT-37 Contraste: texto bom, bordas de controle abaixo de 3:1

- **Regra:** "Strive to meet color contrast minimum standards." (https://developer.apple.com/design/human-interface-guidelines/accessibility#Vision, id accessibility:7)
- **Situação:** Parcial
- **Evidência:** Calculado com os tokens de themes.css: studio-light ink 16,96, ink-2 10,29, ink-3 7,51 sobre --bg; studio-dark 12,67, 8,28, 5,87; github-light 15,8, 10,39, 7,39; nord 10,84, 9,25, 7,25; tokyo-night 10,57, 7,63, 5,85, todos acima de 4,5. Mas `--line-2` (borda de .btn styles.css:148, .stepper :440, .chip :161, trilha do .sw :339) dá 1,91 (studio-light), 1,91 (dark), 2,01, 1,69, 1,68 contra --bg; só `--ctl` (4,56 a 5,66) atende 3:1 e é usado em .runb, .cmdk, .search.
- **Mudança proposta:** Trocar `border:1px solid var(--line-2)` por `var(--ctl)` em .btn, .stepper, .chip, .seg, .newchat, e `.sw{background:var(--ctl)}` (trilha desligada). Bordas de divisão (`--line`) continuam leves. Para o material Liquid Glass, medir o contraste sobre o pior fundo do vidro e usar `prefers-contrast: more` (INT-39).
- **Prioridade:** P1
- **Esforço:** P

### INT-38 Reduzir movimento ok; falta transparência e contraste

- **Regra:** "Be cautious with fast-moving and blinking animations." (https://developer.apple.com/design/human-interface-guidelines/accessibility#Cognitive, id accessibility:32)
- **Situação:** OK
- **Evidência:** styles.css:905-908: `@media (prefers-reduced-motion:reduce)` zera `animation`, `transition` e `scroll-behavior`; `reduced()` em core.js:120 para JS.
- **Mudança proposta:** Manter. Garantir que o spinner novo (INT-31) entre nessa regra.
- **Prioridade:** P2
- **Esforço:** P

### INT-39 Sem tratamento de reduzir transparência, aumentar contraste e cores forçadas

- **Regra:** "Strive to meet color contrast minimum standards." (https://developer.apple.com/design/human-interface-guidelines/accessibility#Vision, id accessibility:7)
- **Situação:** Falta
- **Evidência:** grep em styles.css e js/ não encontra `prefers-reduced-transparency`, `prefers-contrast` nem `forced-colors`. Com a decisão de moldura em material Liquid Glass, as superfícies translúcidas precisam de fallback opaco.
- **Mudança proposta:** `@media (prefers-reduced-transparency:reduce){.top,.side,.bar,.menu,.pop{backdrop-filter:none;background:var(--side-solid)}}`; `@media (prefers-contrast:more){:root{--line:var(--ctl);--ink-2:var(--ink);--ink-3:var(--ink-2)} .btn,.seg,.chip,.stepper{border-width:2px}}`; `@media (forced-colors:active){.sw::after,.fst{forced-color-adjust:none}}`. Adicionar os 3 casos ao shots.py (`--prefs`). Nativo: o sistema aplica sozinho se os materiais forem padrão.
- **Prioridade:** P1
- **Esforço:** M

### INT-40 Tamanho de texto em px fixo

- **Regra:** "Support larger text sizes." (https://developer.apple.com/design/human-interface-guidelines/accessibility#Vision, id accessibility:4)
- **Situação:** Parcial
- **Evidência:** Fontes em px de 12 a 20 em todo styles.css (por exemplo :304 14 px); o zoom de texto do navegador só funciona se a unidade for rem. O corpo padrão do macOS é 13 pt e a página typography diz que Dynamic Type só vale 'onde disponível'; no macOS 26 não há controle de tamanho de texto do sistema para apps.
- **Mudança proposta:** Converter os tamanhos para `rem` (12 = .75rem, 13 = .8125rem, 14 = .875rem, 16 = 1rem, 18 = 1.125rem, 20 = 1.25rem) com `html{font-size:16px}`; oferecer em Ajustes um 'Tamanho do texto' (P, M, G) que altera só `html{font-size}` e as alturas mínimas em `rem`. Spec nativa: estilos de texto do sistema (`.body`, `.callout`, `.footnote`) e Cmd+ e Cmd- no conteúdo.
- **Prioridade:** P2
- **Esforço:** M
- **Conflito com DESIGN.md:** Os tipos 12/13/14/16/18/20 continuam, só mudam de unidade.

### INT-41 VoiceOver: transcrição inteira como região viva

- **Regra:** "Inform VoiceOver when visible content or layout changes occur." (https://developer.apple.com/design/human-interface-guidelines/voiceover#Navigation, id voiceover:7)
- **Situação:** Parcial
- **Evidência:** chat.js:166 `<div class=tx id=tx aria-live=polite>` envolve toda a transcrição; cada turno novo ou atualização de cartão pode ser reanunciado. Há bons marcos: role=toolbar, tablist, menu, search, status (chat.js:151; areas.js:72, :93), cabeçalho h1 do chat (chat.js:164), `aria-current` nos itens. A HIG pede avisar mudanças de conteúdo e agrupar/ordenar elementos.
- **Mudança proposta:** Tirar o `aria-live` do `#tx` e usar uma região viva separada e visualmente oculta que anuncia só: 'Resposta concluída', 'Aprovação necessária: <comando curto>', 'Erro no build Android'. Cada turno vira `role=article` com `aria-labelledby` para 'Você' e 'Tombolo'. Cabeçalhos h2 por seção do inspector para o rotor. Nativo: `AccessibilityNotification.Announcement` e `accessibilityRotor`.
- **Prioridade:** P2
- **Esforço:** M

### INT-42 IA: onde ela é usada e quem responde

- **Regra:** "Communicate where your app uses AI." (https://developer.apple.com/design/human-interface-guidelines/generative-ai#Transparency, id generative-ai:6)
- **Situação:** OK
- **Evidência:** O modelo aparece no composer (chat.js:201), na lista de chats (print: 'Sonnet 5.5, US$ 0,31'), no rodapé do turno (cards.js:87) e nos bots (data.js:134); o raciocínio é recolhível com sparkle (chat.js:110). O app inteiro é de agentes de IA, então o 'comunicar onde há IA' é cumprido pela identificação do modelo.
- **Mudança proposta:** Manter. Se houver resumo gerado (título do chat, `th.title` em chat.js:255), marcar com o ícone sparkle e permitir editar o título (já existe renomear, chat.js:72).
- **Prioridade:** P2
- **Esforço:** P

### INT-43 Expectativas: o que o agente pode e não pode fazer

- **Regra:** "Set clear expectations about what your AI-powered feature can and can’t do." (https://developer.apple.com/design/human-interface-guidelines/generative-ai#Transparency, id generative-ai:7)
- **Situação:** Parcial
- **Evidência:** Estado vazio (`emptyTitle/emptyBody`, en.json:37-38) diz o que pedir; as três permissões têm descrição (en.json:490-492: pergunta sempre, lista permitida, só plano); a barra de configuração explica 'O que o app nunca faz' (en.json:370, views.js:238). Não diz o que o agente não consegue (sem rede, sem executar iOS sem Mac, limites de contexto).
- **Mudança proposta:** No estado vazio, acrescentar 3 linhas 'Faz', 'Pede antes' e 'Não faz' (por exemplo: lê o projeto; pede antes de rodar comandos fora da lista; não acessa a internet nem credenciais). Link 'O que o agente pode fazer' na paleta Cmd+K. Colocar a mesma lista em Ajustes, Aprovações.
- **Prioridade:** P1
- **Esforço:** P

### INT-44 Aprovação antes de ações com efeito

- **Regra:** "Consider consequences and get permission before performing irreversible or potentially problematic tasks." (https://developer.apple.com/design/human-interface-guidelines/generative-ai#Inputs, id generative-ai:15)
- **Situação:** OK
- **Evidência:** Cartão de aprovação com comando, escopo (`apScope`), prazo do hook (`apTimeout`, cards.js:97-105), resultado persistente (permitido uma vez/sempre/regra/negado/expirado) e atalho para gerenciar a lista; modo 'só plano, sem executar'; Parar sempre visível (chat.js:197).
- **Mudança proposta:** Manter. Acrescentar ao cartão o que muda (arquivos afetados, rede, escrita fora de `build/`; já existe `ap16_t2` em en.json:153 como texto de demonstração) e a reversibilidade ('reversível por checkpoint' ou 'irreversível').
- **Prioridade:** P2
- **Esforço:** P

### INT-45 Reverter, refinar e reconhecer a correção

- **Regra:** "Make it easy for people to refine or revert generated results, and acknowledge when their corrections take effect." (https://developer.apple.com/design/human-interface-guidelines/generative-ai#Outputs, id generative-ai:16)
- **Situação:** OK
- **Evidência:** Reverter tudo / Manter arquivos de código / Revisar por arquivo (areas.js:48; print inspector), checkpoints com lista do que se perde (chat.js:121), editar e reenviar, tentar de novo, bifurcar (ui.js:249-253), desfazer por toast (ui.js:275). Estado por arquivo (`kept`, `reverted`) reconhece a decisão.
- **Mudança proposta:** Manter. Falta oferecer 'versões alternativas' (generative-ai:22): botão 'Tentar de novo com outro modelo' no menu da mensagem (reaproveita `retry`, ui.js:250).
- **Prioridade:** P2
- **Esforço:** P

### INT-46 Recusas, bloqueios e ajuda para reformular

- **Regra:** "Help people improve requests when blocked or undesirable results occur." (https://developer.apple.com/design/human-interface-guidelines/generative-ai#Outputs, id generative-ai:17)
- **Situação:** Parcial
- **Evidência:** Há bloqueio por preço de modelo ausente (`estNoPrice`, chat.js:183) e parada por orçamento com 'Alterar orçamento' (chat.js:143-145), ambos com caminho de saída. Não há cartão para recusa do modelo, filtro de segurança ou limite de taxa; hoje isso cairia em texto da resposta.
- **Mudança proposta:** Novo cartão `.card.refusal` (ícone `hand.raised`, título 'O modelo não pôde continuar', motivo curto, e ações 'Reformular' que devolve o texto ao composer e 'Trocar de modelo'). Também cartão de limite de taxa/rede com 'Tentar de novo' e quando volta. Texto sem culpar a pessoa.
- **Prioridade:** P1
- **Esforço:** M

### INT-47 Fontes e alucinação: proveniência só em tooltip

- **Regra:** "Raise awareness about and minimize the chance of hallucinations." (https://developer.apple.com/design/human-interface-guidelines/generative-ai#Inputs, id generative-ai:14)
- **Situação:** Parcial
- **Evidência:** Valores demo têm `data-src` com `title`/tooltip (core.js:62; styles.css:167); as regras e skills aplicadas aparecem em 'applied' (cards.js:54) e atWhen_instructions diz que a resposta cita as regras aplicadas (en.json:624). Mas claims sobre código não trazem link para arquivo:linha por padrão e não há aviso de que o agente pode errar.
- **Mudança proposta:** Rodapé do turno com 'Fontes' visíveis: chips de arquivo:linha (`.lnk`) que abrem o diff ou o arquivo no inspector, e 'verificado por: testes (3 passaram)' quando for o caso. Linha de rodapé do composer: 'Agentes podem errar. Revise as mudanças antes de manter.' (uma vez, dispensável). Tooltip deixa de ser o único caminho.
- **Prioridade:** P2
- **Esforço:** M

### INT-48 Custo, limites e tempo de resposta visíveis

- **Regra:** "Factor processing time into your design." (https://developer.apple.com/design/human-interface-guidelines/generative-ai#Outputs, id generative-ai:20)
- **Situação:** OK
- **Evidência:** Estimativa antes de enviar (min, provável, máx, para em US$ 2,00; chat.js:183-199), orçamento no composer, rodadas e gasto do dia na barra de status (print), indicador de trabalho e fila (chat.js:151, :251), Parar. Raro e bom: o envio é bloqueado se não houver preço.
- **Mudança proposta:** Manter. Ajustes: medidor de contexto (INT-28) e orçamento (INT-27).
- **Prioridade:** P2
- **Esforço:** P

### INT-49 Feedback sobre a resposta (polegar, relatar)

- **Regra:** "Request explicit feedback only when necessary." (https://developer.apple.com/design/human-interface-guidelines/machine-learning#Explicit-feedback, id machine-learning:1)
- **Situação:** Falta
- **Evidência:** A barra de ações da mensagem tem copiar, editar e reenviar, tentar de novo, bifurcar (chat.js:105; ui.js:249-253). Nenhum 'útil/não útil' nem 'relatar' (grep de thumb/rate/helpful vazio). generative-ai:24 e machine-learning:1-3,6 pedem feedback explícito, voluntário, com consequência descrita.
- **Mudança proposta:** Dois botões `hand.thumbsup` e `hand.thumbsdown` na `.mact` (aparecem em hover/foco, como os demais), com popover 'O que deu errado?' (opções guiadas: errado, incompleto, inseguro, outro) e linha 'Enviamos esta resposta e o prompt ao provedor; nada mais' com interruptor 'Incluir o texto da conversa'. Voluntário, sem pedir após cada turno. Reação aplicada na hora (o item fica marcado).
- **Prioridade:** P2
- **Esforço:** M

### INT-50 Privacidade: o que vai para o provedor do modelo

- **Regra:** "Clearly disclose how your app and its model use and store personal information." (https://developer.apple.com/design/human-interface-guidelines/generative-ai#Privacy, id generative-ai:10)
- **Situação:** Parcial
- **Evidência:** Chaves em Keychain e 'o app nunca lê sua assinatura' estão ditos (en.json:336, 385-387). Não há, antes do envio, a lista do que sai do Mac: arquivos lidos, regras, skills, ferramentas MCP e para qual provedor; `ctxTip` só descreve tokens (areas.js:197-200).
- **Mudança proposta:** No envelope de estimativa, link 'O que será enviado': popover com provedor e região, regras e skills ativas, arquivos de contexto e ferramentas MCP, com os que contêm segredos marcados ('.env' fica fora). Em Ajustes, Privacidade: política de retenção do provedor, e interruptor 'Não enviar telemetria'. Quando houver modelo local, mostrar `cpu` 'No seu Mac' (generative-ai:8; privacy:3).
- **Prioridade:** P1
- **Esforço:** M

### INT-51 Selo Demo: honesto, mas só texto e âmbar

- **Regra:** "Set clear expectations about what your AI-powered feature can and can’t do." (https://developer.apple.com/design/human-interface-guidelines/generative-ai#Transparency, id generative-ai:7)
- **Situação:** Parcial
- **Evidência:** styles.css:55 `.demo` pílula âmbar sem ícone; `.demo-note` (:538) em Ajustes; `demoTag` nas branches; ações indisponíveis mostram 'Não disponível nesta demonstração' (en.json:563). Em 720 px o selo é cortado com reticências (styles.css:869). Print: pílula 'Demo' na toolbar.
- **Mudança proposta:** Ícone `testtube.2` + 'Demo', cinza neutro com borda `--ctl`, `data-tip` 'Dados e execuções simuladas', `flex:none` para não truncar. No app nativo o selo some (só existe no protótipo).
- **Prioridade:** P2
- **Esforço:** P

### INT-52 Quando o recurso generativo não está disponível

- **Regra:** "Ensure a great experience even when generative features aren’t available or people opt not to use them." (https://developer.apple.com/design/human-interface-guidelines/generative-ai#Best-practices, id generative-ai:5)
- **Situação:** Parcial
- **Evidência:** Setup lista o que o app precisa (views.js:238) e o envio é bloqueado com motivo se o modelo não tem preço; não há estado de 'sem chave', 'sem rede' ou 'provedor fora do ar' no composer.
- **Mudança proposta:** Estado vazio do composer sem chave: 'Adicione uma chave de API para conversar' com botão 'Abrir Ajustes' (e continuar a navegar, ler código e ver diffs). Estado sem rede: faixa curta 'Sem conexão; tentando de novo em 10 s' com `Tentar agora`.
- **Prioridade:** P2
- **Esforço:** M

### INT-53 Entrada nos provedores: chaves e OAuth dos MCP

- **Regra:** "Always identify the authentication method you offer." (https://developer.apple.com/design/human-interface-guidelines/managing-accounts#Best-practices, id managing-accounts:4)
- **Situação:** Parcial
- **Evidência:** views.js:215: três campos de chave (Anthropic, OpenAI, Google) com 'Testar'; areas.js:252 `mcpauth` marca `signed=true` e mostra toast, simulando o login do servidor MCP. A página pede identificar o método de autenticação, adiar o login e não inventar esquema próprio (managing-accounts:2,4; privacy:16).
- **Mudança proposta:** Rotular cada provedor com o método ('Chave de API', 'Entrar com navegador (OAuth)'); login só quando a pessoa usa o provedor (não no primeiro uso). OAuth do MCP em `ASWebAuthenticationSession`; tokens e chaves no Keychain (privacy:14-15), sem arquivos de texto. Botão 'Sair' e 'Remover chave' em cada linha. Preferir passkey/Sign in with Apple quando houver conta do Tombolo (managing-accounts:3; não aplicável hoje).
- **Prioridade:** P1
- **Esforço:** M

### INT-54 Permissões do sistema com justificativa clara

- **Regra:** "Write copy that clearly describes how your app uses the ability, data, or resource you’re requesting." (https://developer.apple.com/design/human-interface-guidelines/privacy#Requesting-permission, id privacy:7)
- **Situação:** Só nativo
- **Evidência:** Só há a nota 'Precisa da permissão de Gravação de Tela' na captura do Simulador (en.json:257) e 'sem rede, escreve só em build/' (en.json:153). Não há spec de permissões nem de quando pedir.
- **Mudança proposta:** Spec nativa, pedir só no momento do uso (privacy:5-6), sem tela customizada antes do alerta do sistema (privacy:8-10): **Pastas**: `NSOpenPanel` ao 'Abrir pasta…', marcador de escopo de segurança, nunca Acesso Total ao Disco (privacy:18); **Rede**: entitlement `network.client` (sem prompt), mostrar no cartão quando o comando usa rede; **Notificações**: INT-34; **Gravação de Tela**: só ao abrir a aba do simulador iOS, texto 'O Tombolo mostra a janela do Simulador iOS na aba Telefone. Nada é gravado em disco.'; **Automação/Acessibilidade**: não pedir. Registrar uma tabela 'permissão, quando, por quê, o que quebra se negar' em Ajustes, Privacidade, com link para Ajustes do Sistema.
- **Prioridade:** P1
- **Esforço:** M

### INT-55 Conteúdo selecionável e rótulos

- **Regra:** "Make useful text selectable." (https://developer.apple.com/design/human-interface-guidelines/text-views#Best-practices, id text-views:3)
- **Situação:** OK
- **Evidência:** Só o gutter do código tem `user-select:none` (styles.css:416-417) e durante o arraste do divisor (:674); o resto da transcrição e dos rótulos é selecionável (labels:4). Cores de rótulo em níveis ink, ink-2, ink-3 (labels:3).
- **Mudança proposta:** Manter. No app nativo, texto de mensagem em NSTextView selecionável, copiar com Cmd+C e menu contextual padrão.
- **Prioridade:** P2
- **Esforço:** P
