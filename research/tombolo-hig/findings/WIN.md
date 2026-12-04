# WIN: estrutura da janela e navegação (auditoria HIG do Tombolo)

Data da auditoria: 2026-12-03. Corpus HIG baixado hoje. Páginas lidas (última mudança no INDEX; vazio = sem data):

- `designing-for-macos`: October 28, 2026
- `windows`: June 9, 2025
- `split-views`: June 9, 2025
- `sidebars`: June 8, 2026
- `toolbars`: December 16, 2025
- `layout`: September 9, 2026
- `layout-and-organization`: sem data
- `going-full-screen`: June 9, 2025
- `multitasking`: June 9, 2025
- `scroll-views`: June 8, 2026
- `navigation-and-search`: sem data
- `search-fields`: June 8, 2026
- `searching`: June 8, 2026
- `path-controls`: sem data
- `token-fields`: sem data
- `tab-views`: June 5, 2023
- `tab-bars`: June 8, 2026
- `column-views`: sem data
- `outline-views`: sem data
- `lists-and-tables`: June 21, 2023
- `dev-adopting-liquid-glass`: sem data
- `dev-applying-liquid-glass-to-custom-views`: sem data

Notas de método: regras filtradas por plataforma all e macOS em `corpus/rules.jsonl`; protótipo lido em `agent-studio/apps/macos/mockup/src/` (styles.css, js/views.js, ui.js, areas.js, chat.js, core.js) e prints `shots/before/`. Larguras recomendadas e atalhos que não constam no corpus estão marcados como recomendação ou "conhecimento do AppKit". Nada do repositório foi alterado.

**Correção de fato:** a gaveta do inspector não começa em 1180 px. O corte real está em `ui.js:167` (`52+220+480+300 = 1052 px`); 1180 px só esconde o texto longo da pílula Kotlin (`styles.css:851`).

Resumo: Falta 7, Parcial 17, Só nativo 4, OK 1, Não se aplica 1; P0 4, P1 17, P2 9. Total 30.

## Respostas às perguntas

1. **Toolbar:** título é o nome do app (WIN-01); sem botão de sidebar (WIN-02); 11 itens, pílulas e bordas (WIN-03, WIN-04); Run sem estilo prominent (WIN-05); fundo próprio (WIN-06); sem More/personalização (WIN-07) e sem menu bar (WIN-08).
2. **Sidebar e trilho:** o par 52 + 280 não é padrão; alvo é sidebar única flutuante de vidro, seletor de áreas no topo estilo Xcode, busca, seções; 260 padrão, 200 mín., 360 máx. (recomendado); ⌃⌘S recolhe (WIN-09 a WIN-12).
3. **Split e inspector:** divisores e persistência já OK (WIN-13); inspector padrão trailing (WIN-14); estreitar recolhe painéis, sem overlay (WIN-15).
4. **Janelas:** tamanho mínimo, nova janela, restauração, inativa (WIN-16, WIN-18 a WIN-20).
5. **Tela cheia e foco:** WIN-21 e WIN-22.
6. **Busca:** WIN-23 a WIN-25.
7. **Listas, árvore, abas:** WIN-26 a WIN-28 (e WIN-29).
8. **Responsivo:** 1180/1052 e gaveta só do protótipo (WIN-15); 720 e 390 não se aplicam ao Mac (WIN-16, WIN-17).

## Wireframe alvo em 1440 x 900

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────────┐
│ ● ● ●  [⌥ sidebar]  Chats                   [projeto ▾ · main ▾]       [▶ Run ▾][▯ inspector][🔍]   │ toolbar 52 pt, vidro
│                     Tap a room to open it…                                                          │ (título ≤14 + subtítulo)
├──────────────────────┬──────────────────────────────────────────────────────┬───────────────────────┤
│ ╭ sidebar vidro 260 ╮│  transcrição (conteúdo; tema do editor só aqui)      │ inspector 360 (300-640)│
│ │[💬][📖][🤖] áreas ││  ┌──────────────────────────────────────┐            │ [±][📁][☑][🌐][📱]     │
│ │ 🔍 Buscar chats   ││  │ #16 Done · Sonnet 5.5 · $0.31        │            │ ───────────────────── │
│ │ [+ Novo chat]     ││  │ cards de build, timings, checklist   │            │ In this chat · 9      │
│ │ Fixados           ││  └──────────────────────────────────────┘            │  MapHandler.kt  +11   │
│ │  ▸ Run the instr… ││                                                      │  TalkCard.kt     +6   │
│ │ Recentes          ││                                                      │ [Revert all][Review]  │
│ │  ● Tap a room…    ││                                                      │                       │
│ │  ○ Review chat 14 ││                                                      │ In other chats        │
│ │ ▸ Arquivados (3)  ││  ╭ composer ──────────────────────────────────╮     │                       │
│ │                   ││  │ Peça uma mudança…  [Sonnet 5.5▾] [ask▾] ⬆  │     │                       │
│ ╰───────────────────╯│  ╰─────────────────────────────────────────────╯     │                       │
├──────────────────────┴──────────────────────────────────────────────────────┴───────────────────────┤
│ Rodadas 14 de 80 · Contexto 14k                                                     sha 146e891     │ rodapé informativo 24 pt
└─────────────────────────────────────────────────────────────────────────────────────────────────────┘
Estados: sem trilho; sidebar recolhe < ~900 px, inspector < ~760 px; janela mínima 760x520; tela cheia ⌃⌘F.
```

Leitura: leading = sidebar + título; centro = projeto e branch (personalizáveis); trailing = Run prominent, inspector, busca. Aprovação pendente e gasto saem do rodapé para badge no item do inspector e popover de orçamento (WIN-30).

## Achados

### WIN-01 Título da janela é o nome do app
- **Regra:** "Don’t title windows with your app name." https://developer.apple.com/design/human-interface-guidelines/toolbars#Titles (`toolbars:9`)
- **Situação:** Falta
- **Evidência:** js/views.js:20 (`<div class="brand">MARK + Tombolo</div>`) é o único título da toolbar; print en-studio-light-1440. O título do chat ("Tap a room to open it on the venue map", ~40 caracteres) está no cabeçalho do conteúdo (.conv-h h1, styles.css:109), não na toolbar. Regras relacionadas: toolbars:8 (título útil) e toolbars:10 (menos de 15 caracteres).
- **Mudança proposta:** App nativo: título da janela = nome da área ou do item, até 14 caracteres ("Chats", "Agente", "Bots", "Ajustes"), e o título do chat vai em `NSWindow.subtitle` / `.navigationSubtitle` (em SwiftUI: `.navigationTitle("Chats")` + `.navigationSubtitle(chat.title)`), truncado no fim. Protótipo: trocar `.brand` por `<h1 class="wt">` com `font:600 13px`, `max-width:15ch`, e subtítulo `12px` cor secundária. A marca fica no ícone do app e na janela Sobre; o mascote continua nos estados vazios e na barra de status.
- **Prioridade:** P0
- **Esforço:** P
- **Conflito com DESIGN.md:** DESIGN.md/brief: a toolbar lista "ícone + nome Tombolo". Recomendo o lado da Apple: a marca não perde presença (ícone do Dock, Sobre, splash) e não se mexe no logotipo nem no mascote.

### WIN-02 Falta o botão de mostrar/ocultar sidebar no leading
- **Regra:** "Leading edge." https://developer.apple.com/design/human-interface-guidelines/toolbars#Item-groupings (`toolbars:16`)
- **Situação:** Falta
- **Evidência:** js/views.js:19-29: depois dos semáforos vêm marca, projeto, branch; nenhum botão de sidebar. Só existem ⌘/Ctrl+B (js/ui.js:376) e o divisor (Enter em #splitSide, ui.js:214-218). O botão do inspector existe no trailing (views.js:28), o que está certo.
- **Mudança proposta:** Primeiro item após os semáforos: botão `sidebar.leading` (SF Symbol), `aria-pressed`, tooltip "Mostrar/Ocultar barra lateral". Nativo: `NSSplitViewController.toggleSidebar(_:)` / `NavigationSplitView` já cria o botão sozinho. Adicionar View > Mostrar/Ocultar Barra Lateral (padrão AppKit: ⌃⌘S, ver WIN-12).
- **Prioridade:** P0
- **Esforço:** P

### WIN-03 Toolbar com 11 itens e mais de três grupos
- **Regra:** "Minimize the number of groups." https://developer.apple.com/design/human-interface-guidelines/toolbars#Item-groupings (`toolbars:22`)
- **Situação:** Parcial
- **Evidência:** views.js:19-29 e print en-studio-light-1440: semáforos, marca, projeto, branch, pílula Kotlin, busca/⌘K, selo Demo, Run dividido, lua, globo, inspector. Quatro regiões de peso igual, sem separação clara entre navegação, ação e utilidades; em 1180 px já corta (styles.css:926-934 esconde nome da marca, pílula e texto da busca).
- **Mudança proposta:** Estrutura alvo (3 grupos): LEADING [sidebar][título da área + subtítulo do chat]; CENTRO [projeto ▾ · branch ▾] (itens personalizáveis); TRAILING [Run (prominent)][inspector][busca]. Saem da toolbar: tema e idioma (Ajustes e menu View, a aparência segue o sistema), pílula Kotlin (vai para o popover do projeto e a barra de status), selo Demo (vira faixa no conteúdo ou subtítulo "Demonstração"), estados de demo (menu Debug). Ver wireframe.
- **Prioridade:** P0
- **Esforço:** M
- **Conflito com DESIGN.md:** DESIGN.md pede uma ênfase de cor por tela; reduzir a toolbar ajuda. O projeto e a branch aparecem também no composer ("main"), então sobra duplicidade a remover.

### WIN-04 Pílulas, bordas e texto onde a Apple pede símbolos sem borda
- **Regra:** "Prefer system-provided symbols without borders." https://developer.apple.com/design/human-interface-guidelines/toolbars#Actions (`toolbars:14`)
- **Situação:** Parcial
- **Evidência:** styles.css:47-62: .gchip (borda 1px, radius 999px), .demo (pílula âmbar), .cmdk (borda, fundo), .runb/.runt (borda). Itens sem borda já corretos: .ib da lua e do globo. Print en-studio-light-1440 confirma. Regras: toolbars:14, toolbars:13, toolbars:23.
- **Mudança proposta:** Todos os itens da toolbar viram símbolo sem borda, em grupos que o próprio vidro desenha (`.ib` 32 px, sem `border`, hover 8%). Projeto e branch: rótulo de texto com chevron no centro, sem caixa. Quando houver mais de um botão com texto, separar com espaço fixo (toolbars:23). Símbolos SF: `play.fill` (Run), `sidebar.leading`, `sidebar.trailing`, `magnifyingglass`, `arrow.triangle.branch`, `folder`.
- **Prioridade:** P1
- **Esforço:** M

### WIN-05 Run não é a ação principal prominent
- **Regra:** "Use the `.prominent` style for key actions such as Done or Submit." https://developer.apple.com/design/human-interface-guidelines/toolbars#Actions (`toolbars:15`)
- **Situação:** Parcial
- **Evidência:** styles.css:55-62: .runb tem fundo neutro (surface-2) e borda; só o ícone usa accent. Está no trailing, correto. Há um segundo botão forte no composer (Enviar), então duas ações principais na mesma tela.
- **Mudança proposta:** Run vira o único item `.prominent` da toolbar (`NSToolbarItem` com `.isNavigational`/estilo `.prominent` no SwiftUI: `.buttonStyle(.borderedProminent)` dentro de `ToolbarItem`), tint no accent, texto "Run" + menu de alvo como chevron no mesmo grupo. Enviar no composer fica sem tint de accent (símbolo `arrow.up.circle.fill` cinza até haver texto).
- **Prioridade:** P1
- **Esforço:** P
- **Conflito com DESIGN.md:** DESIGN.md: uma ênfase de cor por tela. Conflito real entre Run (toolbar) e Enviar (composer). Recomendo o accent em Run quando há um build a rodar e Enviar neutro; decidir com a Luisa.

### WIN-06 Toolbar com fundo e borda próprios
- **Regra:** "Reduce the use of toolbar backgrounds and tinted controls." https://developer.apple.com/design/human-interface-guidelines/toolbars#Best-practices (`toolbars:4`)
- **Situação:** Falta
- **Evidência:** styles.css:41 `.top{background:var(--chrome);border-bottom:1px solid var(--div)}`; styles.css:43 usa --chrome em top, rail, status, mbar. A decisão do brief (moldura segue o sistema, com material estilo Liquid Glass) ainda não está aplicada nos prints before.
- **Mudança proposta:** Nativo: `NSToolbar` padrão, sem `backgroundColor`; o vidro e o scroll edge effect vêm do sistema (`.scrollEdgeEffectStyle(.soft, for: .top)`); o conteúdo informa a cor da barra. Protótipo: `.top{background:color-mix(in srgb,var(--canvas) 72%,transparent);backdrop-filter:blur(24px) saturate(1.6);border-bottom:0}` e uma sombra de 1px só quando a transcrição rola sob a barra (`.tx.scrolled`). Conferir contraste 7:1 do título sobre o vidro nos dois modos.
- **Prioridade:** P1
- **Esforço:** M
- **Conflito com DESIGN.md:** Contraste 7:1 sobre material translúcido; validar com a transcrição rolando por baixo.

### WIN-07 Sem menu More e sem personalização da toolbar
- **Regra:** "In iPadOS and macOS apps, consider letting people customize the toolbar to include their most common items." https://developer.apple.com/design/human-interface-guidelines/toolbars#Best-practices (`toolbars:3`)
- **Situação:** Só nativo
- **Evidência:** O protótipo corta itens por media query (styles.css:926-934) em vez de levá-los ao menu de estouro. Não há "Personalizar barra de ferramentas".
- **Mudança proposta:** Nativo: `NSToolbar` com `allowsUserCustomization = true`, `autosavesConfiguration = true`, identifiers estáveis (`toolbar.sidebar`, `toolbar.project`, `toolbar.branch`, `toolbar.run`, `toolbar.inspector`, `toolbar.search`); só o grupo central é personalizável, leading fixo (toolbars:16). Prioridade de estouro (primeiro a ir para o More): branch, projeto, depois busca; nunca Run, sidebar nem inspector. Spec, não demonstrável em HTML.
- **Prioridade:** P1
- **Esforço:** M

### WIN-08 Ações só existem na toolbar e na paleta; não há barra de menus
- **Regra:** "Make every toolbar item available as a command in the menu bar." https://developer.apple.com/design/human-interface-guidelines/toolbars#macOS (`toolbars:27`)
- **Situação:** Só nativo
- **Evidência:** Não há menu bar no protótipo; atalhos soltos em js/ui.js:375-379 e views.js:352 (⌘K, ⌘B, ⌘, e /).
- **Mudança proposta:** Todo item da toolbar vira comando de menu: Arquivo (Novo chat ⌘N, Nova janela ⇧⌘N), Editar (Buscar ⌘F), View (Mostrar/Ocultar barra lateral, Mostrar/Ocultar inspector, Entrar em tela cheia ⌃⌘F, Personalizar barra de ferramentas), Run (Executar ⌘R, Alvo), Janela (padrão). Spec do app nativo.
- **Prioridade:** P1
- **Esforço:** M

### WIN-09 Trilho de 52 px + sidebar de 280 px não é o padrão do macOS 26
- **Regra:** "Extend visually rich content beneath the sidebar." https://developer.apple.com/design/human-interface-guidelines/sidebars#Best-practices (`sidebars:1`)
- **Situação:** Parcial
- **Evidência:** styles.css:35-36 grade 52px | var(--side-w,280px) | main | var(--right-w,360px); .rail (styles.css:66-72) com 3 áreas no topo e varinha, cubo e engrenagem embaixo; .side opaca com border-right (styles.css:75). Print en-studio-light-1440. Padrão do macOS 26 (HIG sidebars + dev-adopting): uma sidebar única flutuante de vidro, com seções, e conteúdo se estendendo por baixo.
- **Mudança proposta:** Remover o trilho. Sidebar única (default 260, mín. 200, máx. 360; valores recomendados, a HIG não fixa números, ver split-views:5), de cima para baixo: (1) navegador de áreas no estilo Xcode: 3 ícones `bubble.left.and.bubble.right`, `book`, `cpu` em controle segmentado só com símbolos, ⌘1 a ⌘3; (2) campo de busca; (3) botão Novo chat; (4) lista de chats em seções Fixados, Recentes, Arquivados (disclosure). Engrenagem vira Ajustes (⌘,); Setup e Demo vão para o menu da app. Resultado: ganha-se 52 px e some a segunda coluna de navegação. Alternativa se a Luisa quiser manter o trilho: ele só pode existir recolhido (ícones) como modo da própria sidebar, nunca como coluna extra.
- **Prioridade:** P0
- **Esforço:** G
- **Conflito com DESIGN.md:** DESIGN.md fixa "rail 52 | sidebar 280 (220 a 440)". Conflito direto; recomendo o lado da Apple, porque duas colunas de navegação não existem em nenhum app padrão do macOS 26 e o trilho custa 52 px sem ganho. 280 e 220 a 440 não contrariam a HIG; só o trilho.

### WIN-10 Sidebar opaca, colada às bordas, sem vidro nem extensão do conteúdo por baixo
- **Regra:** "Extend content beneath sidebars and inspectors." https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass#Navigation (`dev-adopting-liquid-glass:19`)
- **Situação:** Falta
- **Evidência:** styles.css:75 `.side{background:var(--side);border-right:1px solid var(--div)}`; colunas encostadas, sem inset. Itens: sidebars:1, dev-adopting-liquid-glass:19 e :2.
- **Mudança proposta:** Nativo: `NavigationSplitView` / `NSSplitViewItem(sidebarWithViewController:)` dá o vidro flutuante sem código; conteúdo da transcrição com `backgroundExtensionEffect()`. Protótipo: `.side{margin:8px 0 8px 8px;border-radius:18px;background:color-mix(in srgb,var(--canvas) 62%,transparent);backdrop-filter:blur(28px) saturate(1.5);border:0;box-shadow:0 0 0 .5px rgba(0,0,0,.12),0 8px 24px rgba(0,0,0,.12)}` e o fundo do main continuando por trás.
- **Prioridade:** P1
- **Esforço:** M
- **Conflito com DESIGN.md:** Texto da sidebar precisa manter 7:1 sobre o vidro; usar cores de sistema para o texto da sidebar e testar "Reduzir transparência" (dev-adopting-liquid-glass:3).

### WIN-11 Aparência da seleção da sidebar e da lista
- **Regra:** "To support navigation, persistently highlight the current selection in each pane that leads to the detail view." https://developer.apple.com/design/human-interface-guidelines/split-views#Best-practices (`split-views:1`)
- **Situação:** Parcial
- **Evidência:** styles.css:67-70: item do trilho selecionado = fundo + barra de 2px em accent embaixo; chat selecionado = fundo cinza (print: "Tap a room to open it…"). Não há estado diferente para janela inativa. Regras: split-views:1, sidebars:8.
- **Mudança proposta:** Seleção padrão do sidebar: retângulo arredondado (raio 8 px, margem 8 px dos lados) preenchido com a cor de seleção do sistema (accent do sistema com a janela ativa; cinza neutro com a janela inativa). Ícones da sidebar seguem o accent do sistema (sidebars:8); usar cor fixa só em ícones de status. Remover a barra de 2px do trilho. Nativo: `List(selection:)` com `.listStyle(.sidebar)`.
- **Prioridade:** P1
- **Esforço:** P
- **Conflito com DESIGN.md:** DESIGN.md: uma ênfase de cor por tela. Seleção em accent mais ícones em accent mais Run prominent ultrapassa isso; recomendo seleção em cinza translúcido (`controlAccentColor` só no foco de teclado) e deixar o accent para Run.

### WIN-12 Recolher e mostrar a sidebar: faltam menu, botão e recolhimento automático
- **Regra:** "Consider letting people hide the sidebar." https://developer.apple.com/design/human-interface-guidelines/sidebars#Best-practices (`sidebars:5`)
- **Situação:** Parcial
- **Evidência:** OK: ⌘/Ctrl+B (ui.js:376), arrasto abaixo de min-48 colapsa (ui.js:165 COLLAPSE_PAST e 205-206), duplo clique restaura 280 (ui.js:213), largura guardada separada do estado off (core.js:13 sideW/sideOff). Falta: botão na toolbar (WIN-02), item no menu View, recolher sozinha em janela estreita (ui.js:170-175 só encolhe até o mínimo; sidebars:11).
- **Mudança proposta:** Atalho padrão AppKit para Mostrar/Ocultar barra lateral: ⌃⌘S (conhecimento do AppKit; não consta no corpus, confirmar no Xcode). ⌘B colide com negrito e com a convenção de editores; liberar. Inspector: ⌥⌘I ou o atalho que o app escolher (a tabela de keyboards.md:102 lista ⌥⌘I para inspector). Regra de estreitamento: abaixo de ~ 900 px a sidebar recolhe sozinha; abaixo de ~ 760 px o inspector também; ao alargar, volta o estado que a pessoa tinha.
- **Prioridade:** P1
- **Esforço:** P

### WIN-13 Divisores, larguras mínimas e persistência
- **Regra:** "Set reasonable defaults for minimum and maximum pane sizes." https://developer.apple.com/design/human-interface-guidelines/split-views#macOS (`split-views:5`)
- **Situação:** OK
- **Evidência:** styles.css:667-675 e ui.js:164-232: alça de 8 px com linha de 2px no hover, `role=separator` com aria-valuemin/max, setas movem 8 px (⇧ 32), Home/End, Enter recolhe, duplo clique restaura. Larguras 220/280/440 e 300/360/640, MAIN_MIN 480, guardadas em prefs (core.js:13). Divisor visível é a borda de 1 px, compatível com split-views:8 (thin).
- **Mudança proposta:** Nativo: `NSSplitView.dividerStyle = .thin`, `autosaveName`, `NSSplitViewItem.minimumThickness/maximumThickness`, `holdingPriority`; SwiftUI: `.navigationSplitViewColumnWidth(min:ideal:max:)` e `.inspectorColumnWidth(min:ideal:max:)`. Manter o desenho dos limites; apenas reavaliar o máximo de 440 da sidebar (alto para uma lista de chats).
- **Prioridade:** P2
- **Esforço:** P

### WIN-14 Inspector como painel trailing padrão
- **Regra:** "Consider using split views to build sidebar layouts with an inspector panel." https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass#Navigation (`dev-adopting-liquid-glass:17`)
- **Situação:** Parcial
- **Evidência:** styles.css:325 `.right` com borda esquerda e fundo --side opaco; cabeçalho próprio .rhead com abas e segundo botão de ocultar (views.js:68). Modo código muda a coluna para `minmax(560px,52%)` e esconde a sidebar sozinho (styles.css:37-38).
- **Mudança proposta:** Nativo: `.inspector(isPresented:)` com `.inspectorColumnWidth(min: 300, ideal: 360, max: 640)` ou `NSSplitViewItem(inspectorWithViewController:)`; botão para abri-lo no trailing da toolbar (já existe, views.js:28; símbolo `sidebar.trailing`); remover o segundo botão de ocultar dentro do painel (um só caminho + menu View). O modo código não deve esconder a sidebar nem forçar 52%: abrir o arquivo no inspector com a largura que a pessoa escolheu, ou numa janela própria.
- **Prioridade:** P1
- **Esforço:** M

### WIN-15 Janela estreita: gaveta de 1052/1180 px em vez de recolher painéis
- **Regra:** "Consider letting people hide a pane when it makes sense." https://developer.apple.com/design/human-interface-guidelines/split-views#macOS (`split-views:6`)
- **Situação:** Parcial
- **Evidência:** O limite real da gaveta é calculado em ui.js:167: wide = 52 + 220 + 480 + 300 = 1052 px; o 1180 do brief só afeta `.gchip .long` (styles.css:851). Em 1180 px (print en-studio-dark-1180) o inspector está acoplado. Abaixo de 1052 vira overlay fixo com sombra (styles.css:853-857), padrão de tablet, não de Mac.
- **Mudança proposta:** No Mac: sem overlay. Ordem de recolhimento ao estreitar: sidebar (sidebars:11), depois inspector, sempre com o botão da toolbar para reabrir (split-views:7). Registrar 1052 e 1180 como valores só do protótipo; no app a janela tem tamanho mínimo (WIN-16).
- **Prioridade:** P1
- **Esforço:** P

### WIN-16 Tamanho mínimo, redimensionamento e layouts 720/390 px
- **Regra:** "Make sure that your windows adapt fluidly to different sizes to support multitasking and multiwindow workflows." https://developer.apple.com/design/human-interface-guidelines/windows#Best-practices (`windows:1`)
- **Situação:** Só nativo
- **Evidência:** O protótipo adapta de 1440 a 390 px (styles.css:857-935; ui.js:166 desk = vw >= 720). Num app de Mac não existe viewport de 390 px; a janela tem tamanho mínimo.
- **Mudança proposta:** Nativo: `window.minSize` ≈ 760 × 520 pt (recomendação: sidebar 220 + main 480 + folga; validar), tamanho inicial 1280 × 800 centrado, sem máximo; `.windowResizability(.contentMinSize)`. Mais baixo que isso não há layout alternativo. O comportamento de 390/720 é do protótipo web e de um eventual cliente iOS; manter no repositório marcado como "protótipo".
- **Prioridade:** P1
- **Esforço:** P

### WIN-17 Barra de abas inferior em < 720 px não se aplica ao Mac
- **Regra:** "Use a tab bar to support navigation, not to provide actions." https://developer.apple.com/design/human-interface-guidelines/tab-bars#Best-practices (`tab-bars:1`)
- **Situação:** Não se aplica
- **Evidência:** styles.css:857-898 (.mbar, grid de 58 px) e views.js:36-39. Também esconde a barra de status e o trilho (styles.css:866).
- **Mudança proposta:** Não levar para o app de Mac. Documentar como layout do protótipo web / futuro iPhone, onde a tab bar (HIG tab-bars, só iOS) faz sentido, com no máximo 5 abas.
- **Prioridade:** P2
- **Esforço:** P

### WIN-18 Janela inativa e semáforos desenhados em HTML
- **Regra:** "Main." https://developer.apple.com/design/human-interface-guidelines/windows#macOS-window-states (`windows:10`)
- **Situação:** Falta
- **Evidência:** styles.css:47 `.lights i` com #FF5F57/#FEBC2E/#28C840 fixos (views.js:19); não há handler de foco da janela (grep por blur/inactive só devolve campos). Regras: windows:12 e windows:13 (inativa sem vibrancy, botões cinza), windows:4 (sem janela custom).
- **Mudança proposta:** Nativo: janela padrão do sistema (`NSWindow` com `titlebarAppearsTransparent` ou toolbar unificada); semáforos, estados key/main/inativa vêm do sistema. Protótipo: `window.addEventListener('blur'/'focus')` → `<html data-win="inactive">`; semáforos viram cinza (`#B8B8BC`), sidebar sem blur e texto secundário a 60%.
- **Prioridade:** P1
- **Esforço:** P

### WIN-19 Abrir chat em nova janela ou aba
- **Regra:** "Consider providing the option to view content in a new window." https://developer.apple.com/design/human-interface-guidelines/windows#Best-practices (`windows:3`)
- **Situação:** Falta
- **Evidência:** js/ui.js:267-270 menu do chat só tem renomear, arquivar etc.; não há duplo clique, clique direito (grep de contextmenu vazio) nem comando de nova janela.
- **Mudança proposta:** Padrão: um chat por seleção na mesma janela (windows:3 pede evitar novas janelas como comportamento padrão). Opção: duplo clique ou menu de contexto "Abrir em nova janela" (⌥⌘N); útil para vigiar um agente em execução enquanto se trabalha em outro. SwiftUI: `WindowGroup(for: Chat.ID.self)` + `openWindow(value:)`. Abas do sistema (`tabbingMode`) só se a pessoa usar Janela > Mesclar; sem abas próprias de chat. Habilitar também o menu de contexto (botão direito) nas linhas.
- **Prioridade:** P1
- **Esforço:** M

### WIN-20 Restauração de estado: só larguras são lembradas
- **Regra:** "Retain people’s expansion choices." https://developer.apple.com/design/human-interface-guidelines/outline-views#Best-practices (`outline-views:7`)
- **Situação:** Parcial
- **Evidência:** core.js:13 guarda sideW/rightW/sideOff/rightOff, tema e idioma. Chat atual, aba do inspector, pastas abertas (S.open, chat.js:10, em memória; areas.js:6 reabre 3 pastas fixas) e rolagem não sobrevivem ao recarregar.
- **Mudança proposta:** Persistir por janela: chat selecionado, aba do inspector, pastas expandidas por projeto (outline-views:7), posição de rolagem do composer e rascunho. Nativo: `@SceneStorage`/`NSWindowRestoration`, `autosaveName` da toolbar e dos splits, `NSWindow.setFrameAutosaveName`.
- **Prioridade:** P1
- **Esforço:** M

### WIN-21 Tela cheia do sistema (⌃⌘F)
- **Regra:** "Always let people choose when to enter full-screen mode." https://developer.apple.com/design/human-interface-guidelines/going-full-screen#macOS (`going-full-screen:11`)
- **Situação:** Só nativo
- **Evidência:** Sem implementação no protótipo (nem botão, nem menu). Regras: going-full-screen:9 (usar a experiência do sistema), :11 (⌃⌘F, botão verde, menu View), :2 (não redimensionar a janela por código), :4 (Dock acessível).
- **Mudança proposta:** Nativo: `NSWindow.collectionBehavior = .fullScreenPrimary`, `toggleFullScreen(_:)`, item "Entrar em tela cheia" no menu View (⌃⌘F, o sistema já oferece). Não criar modo de tela cheia próprio nem esconder o Dock. Em tela cheia a toolbar fica sob a barra de menus revelável; o layout só ganha largura (inspector pode ficar acoplado). Câmera/notch (layout:14) é resolvido pelo sistema.
- **Prioridade:** P1
- **Esforço:** P

### WIN-22 Modo foco: ocultar sidebar e inspector juntos e restaurar
- **Regra:** "Prioritize content by temporarily hiding toolbars and navigation controls." https://developer.apple.com/design/human-interface-guidelines/going-full-screen#Best-practices (`going-full-screen:7`)
- **Situação:** Parcial
- **Evidência:** As larguras são separadas dos estados off (core.js:13; ui.js:229-231 togglePanel), então reabrir devolve a largura anterior. Falta um comando único para ocultar os dois e voltar ao estado anterior.
- **Mudança proposta:** Comando View > "Ocultar painéis" (sem atalho padrão da Apple; sugestão ⌥⌘⇧B ou deixar sem atalho). Guarda `{side,right}` antes de ocultar; o mesmo comando restaura; a toolbar mostra os botões de sidebar e inspector como porta de volta (split-views:7). Não ocultar Run nem a barra de status de aprovação (going-full-screen:3).
- **Prioridade:** P2
- **Esforço:** P

### WIN-23 Busca na toolbar: campo central em vez de trailing
- **Regra:** "Put a search field at the trailing side of the toolbar for many common uses." https://developer.apple.com/design/human-interface-guidelines/search-fields#iPadOS-macOS (`search-fields:18`)
- **Situação:** Parcial
- **Evidência:** styles.css:556-558 `.cmdk` centralizado (`margin:0 auto`, 280 px) com rótulo "Search or run a command" e ⌘K; é paleta e busca ao mesmo tempo. Em 720-1279 px vira ícone (styles.css:926-928). Regras: search-fields:18, searching:1, searching:2.
- **Mudança proposta:** Trailing da toolbar: item de busca (`NSSearchToolbarItem` / `.searchable(placement: .toolbar)`, ⌘F) que expande ao receber foco, filtra chats e conteúdo da janela. A paleta ⌘K continua como comando do app, aberta pelo menu e pelo atalho, sem campo na toolbar. Assim há uma localização de busca identificada (searching:2) e a paleta fica como recurso avançado.
- **Prioridade:** P1
- **Esforço:** M
- **Conflito com DESIGN.md:** DESIGN.md: modal só para a paleta; mantém. O campo ⌘K central sai da toolbar; a paleta continua modal.

### WIN-24 Busca da sidebar com "/"
- **Regra:** "Include search at the top of the sidebar when filtering content or navigation there." https://developer.apple.com/design/human-interface-guidelines/search-fields#iPadOS-macOS (`search-fields:19`)
- **Situação:** Parcial
- **Evidência:** chat.js:37 campo `#q` com selo "/", ui.js:377 abre com a tecla / fora de campos, Esc limpa (ui.js:379), contagem de resultados e realce (chat.js:62). Posição no topo da sidebar é a recomendada (search-fields:19). A tecla "/" é convenção de web, não de Mac.
- **Mudança proposta:** Manter o campo no topo da sidebar (`.searchable(placement: .sidebar)`; pílula de busca padrão, sem borda dupla). Foco por ⌘F quando a sidebar está ativa; tecla solta "/" sai, porque conflita com digitar-para-selecionar nas listas do AppKit. Esc limpa e devolve o foco à lista (já ok).
- **Prioridade:** P2
- **Esforço:** P

### WIN-25 Paleta: sem buscas recentes, escopos nem tokens
- **Regra:** "Provide suggestions to make searching easier." https://developer.apple.com/design/human-interface-guidelines/searching#Best-practices (`searching:4`)
- **Situação:** Falta
- **Evidência:** js/ui.js:307-320 e i18n pg_chats/pg_commands/pg_files/pg_settings/pg_tasks: resultados agrupados, mas sem escopo escolhido, sem recentes quando vazio e sem tokens. Regras: searching:3, searching:4, searching:5, search-fields:3, :6, :7, :8; token-fields:1, :2.
- **Mudança proposta:** Paleta vazia mostra "Recentes" (últimas 5 buscas e comandos, botão Limpar; chats podem ter conteúdo sensível, searching:5). Escopo padrão "Tudo" (search-fields:7) com tokens que o usuário converte: `Chats`, `Arquivos`, `Comandos`, `Tarefas` (NSTokenField / `.searchScopes`), sugestões ligadas aos tokens (search-fields:9). Placeholder diz o escopo (search-fields:1).
- **Prioridade:** P2
- **Esforço:** M

### WIN-26 Lista de chats
- **Regra:** "Provide appropriate feedback when people select a list item." https://developer.apple.com/design/human-interface-guidelines/lists-and-tables#Best-practices (`lists-and-tables:3`)
- **Situação:** Parcial
- **Evidência:** chat.js:50-60: linha com título, hora, badge de estado + texto, modelo e custo em até 3 linhas; seções Fixados/Recentes/Arquivados (chat.js:61-66, disclosure de arquivados). Ação por botão `.more` visível só no hover (styles.css:583) e sem menu de contexto. Truncamento com tooltip (chat.js:68). Estado sempre com ícone e texto: ok.
- **Mudança proposta:** Nativo: `List` com `.listStyle(.sidebar)`; linha de duas linhas (título; estado · modelo · custo), hora à direita, menu de contexto no botão direito e swipe (Arquivar, Fixar), ⏎ renomeia (F2 já existe, ui.js:378). Manter as seções (sidebars:3 e :6, no máximo dois níveis).
- **Prioridade:** P2
- **Esforço:** M

### WIN-27 Árvore de arquivos do inspector
- **Regra:** "Make it easy for people to expand or collapse nested containers." https://developer.apple.com/design/human-interface-guidelines/outline-views#Best-practices (`outline-views:6`)
- **Situação:** Parcial
- **Evidência:** areas.js:75-81: botões com chevron e `aria-expanded`; sem setas ←/→, sem ⌥-clique para expandir tudo, estado em memória (S.open), sem reticências no meio (outline-views:10), sem ordenação. Filtro de busca presente (areas.js:60, outline-views:11).
- **Mudança proposta:** Nativo: `NSOutlineView` / `OutlineGroup` com `DisclosureGroup`; ← recolhe, → expande, ⌥-clique expande filhos, estado persistido por projeto (outline-views:7), truncar nomes no meio. Coluna de estado A/M à direita (já existe, `.fmk`).
- **Prioridade:** P2
- **Esforço:** M

### WIN-28 Abas de ícone do inspector
- **Regra:** "Avoid providing more than six tabs in a tab view." https://developer.apple.com/design/human-interface-guidelines/tab-views#Best-practices (`tab-views:5`)
- **Situação:** Parcial
- **Evidência:** areas.js:29-32 e styles.css:726-733: 5 abas (Changes, Arquivos, Tarefas, Browser, Device) de ícone com sublinhado em accent; abaixo de 560 px de container só a aba ativa mostra rótulo. tab-views:5 permite até 6; tab-views:3 pede rótulo que descreva o conteúdo.
- **Mudança proposta:** Substituir o sublinhado por controle segmentado só com símbolos no topo do inspector, no estilo da barra de seleção do Xcode (`Picker` `.segmented` com `Label`, ou `NSSegmentedControl` com `.selectOne`), tooltips e ⌥⌘1 a ⌥⌘5. Símbolos candidatos (conferir no app SF Symbols): `plus.forwardslash.minus`, `folder`, `checklist`, `safari` ou `globe`, `iphone`. Contador de Changes vira badge discreto.
- **Prioridade:** P2
- **Esforço:** P

### WIN-29 Caminho do arquivo no modo código
- **Regra:** "Use a path control in the window body, not the window frame." https://developer.apple.com/design/human-interface-guidelines/path-controls#Best-practices (`path-controls:1`)
- **Situação:** Parcial
- **Evidência:** views.js:148 monta o caminho como texto com "/" no cabeçalho do código; é conteúdo do corpo, não da moldura (path-controls:1 pede corpo, não toolbar nem barra de status).
- **Mudança proposta:** Nativo: `NSPathControl` (estilo padrão) no corpo, acima do editor, com menu para abrir pastas; mantido fora da toolbar.
- **Prioridade:** P2
- **Esforço:** P

### WIN-30 Barra de status inferior com informação crítica
- **Regra:** "Avoid putting critical information or actions in a bottom bar, because people often relocate a window in a way that hides its bottom edge." https://developer.apple.com/design/human-interface-guidelines/windows#macOS-window-states (`windows:14`)
- **Situação:** Parcial
- **Evidência:** styles.css:36 linha de 28 px; views.js:40-55 mostra contexto, rodadas, gasto do dia, estado do agente (inclui "Agent waiting"), bots ativos e sha. Também o rodapé do trilho (Ajustes, Setup) e o composer ficam na borda inferior. Regras: windows:14, layout:13, sidebars:12.
- **Mudança proposta:** Manter a barra só com dados informativos ligados ao conteúdo selecionado (rodadas, contexto, sha). Aprovação pendente e estado do agente vão para a toolbar (badge no item do inspector ou subtítulo) e para o próprio chat; gasto do dia vai para o popover de orçamento. Ajustes sai do rodapé da sidebar (menu do app ⌘,). Pessoas movem a janela para baixo da borda da tela e perdem o que está embaixo.
- **Prioridade:** P1
- **Esforço:** M
- **Conflito com DESIGN.md:** DESIGN.md/brief preveem a barra de status; recomendo mantê-la, mas sem o que é crítico. Composer na borda inferior é inevitável em chat e fica fora desta regra.

