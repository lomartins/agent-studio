# Notas (uma linha por achado; [id] = sources.jsonl; A/B/C = grau; obs = observado, rep = relatado, inf = inferido)

## As 11 páginas pedidas
- [1] A obs: Mac = tela grande, uso parado, teclado e ponteiro, sessões de minutos a horas, várias apps abertas, transições ativa/inativa suaves; recursos: barra de menus, arquivos, tela cheia, Dock. Mudança 2026-10-28 (toque).
- [1] A obs: boas práticas: menos níveis e menos modalidade em telas grandes; redimensionar, ocultar, mover janelas; tela cheia; barra de menus com todos os comandos; atalhos; personalização da toolbar e das cores; em toque, alvos maiores sem mudar densidade.
- [2] A obs: 8 princípios (Purpose, Agency, Responsibility, Familiarity, Flexibility, Simplicity, Craft, Delight); "Help people recover from mistakes"; "Provide a clear rationale when asking for permission"; "Simplicity isn't minimalism". Mudança 2026-06-08.
- [3] A obs: Navigation and search é índice: path controls, search fields, sidebars, tab bars, token fields. Sem data.
- [4] A obs: Presentation é índice: action sheets, alerts, page controls, panels, popovers, scroll views, sheets, windows. Sem data.
- [5] A obs: tela cheia: usar a do sistema (toggleFullScreen), Control-Command-F, botão da janela e item no View; não oferecer menu próprio de modos; não redimensionar a janela por código; ocultar toolbar só com forma confiável de trazer de volta. Mudança 2025-06-09.
- [6] A obs: Dock menu: itens de alto valor (janelas abertas, ações úteis com o app em segundo plano); os mesmos comandos em outro lugar; applicationDockMenu(_:). Sem data.
- [7] A obs: toolbar: título útil, nunca o nome do app, < 15 caracteres; até 3 grupos; símbolos do sistema sem borda; um só .prominent, no trailing; leading = sidebar e título; trailing = inspector, busca, More; reduzir fundos e controles tingidos; ScrollEdgeEffectStyle; macOS: todo item da toolbar também na barra de menus; itens sem bezel. Mudança 2025-12-16.
- [8] A obs: materiais: Liquid Glass só na camada de controles e navegação, nunca no conteúdo; usar com parcimônia; regular para texto (sidebars, popovers, alerts), clear só sobre mídia, com dimming 35% se o fundo for claro; vibrancy; macOS: behind-window e within-window. Mudança 2025-09-09.
- [9] A obs: arquivos: New/Open/Open Recent no menu File; autosave sem pedir; Quick Look; ponto no botão fechar só sem autosave; "Edited" no título. Mudança 2024-06-10.
- [10] A obs: ícones: forma simples, peso igual ao do texto vizinho, consistência de traço; sem estado selecionado próprio em componentes do sistema; rótulo de acessibilidade; tabela de SF Symbols padrão (square.and.pencil, magnifyingglass, line.3.horizontal.decrease, ellipsis, trash, arrow.uturn.backward). Mudança 2025-06-09.
- [11] A obs: Adopting Liquid Glass: componentes padrão ganham o material sozinhos; reduzir fundos próprios em split views, tab bars e toolbars; testar com Reduzir Transparência e Aumentar Contraste; split view para sidebar + inspector; estender conteúdo sob sidebar e inspector (background extension); ícone em camadas no Icon Composer; rótulo de acessibilidade em todo ícone; janelas de qualquer tamanho; cabeçalhos de seção em Title Case, não caixa alta.
- [12] A obs: glassEffect(_:in:) usa regular em cápsula por padrão; .tint, .interactive; GlassEffectContainer para desempenho e morph.
- [13] A obs: NSGlassEffectView (AppKit): contentView, cornerRadius, style, tintColor.
- [14] A obs: ScrollEdgeEffectStyle automatic/hard/soft; hard mais opaco, para texto denso sob toolbar.
- [15] A obs: Landmarks: NavigationSplitView, backgroundExtensionEffect(), toolbar em grupos, ícone com 4 camadas no Icon Composer.

## Páginas relacionadas do corpus (16 a 62)
- [16] A obs: sidebar: deixar ocultar; até 2 níveis; macOS: recolher sozinha ao estreitar a janela; nada crítico no fundo da sidebar.
- [17] A obs: split view: seleção persistente em cada painel; min/max que mantêm o divisor visível; ocultar painéis; várias formas de reabrir (botão, menu, atalho); divisor fino 1 pt.
- [18] A obs: janela main/key/inactive; janelas custom devem usar aparências do sistema para o estado ativo e inativo; evitar informação ou ação crítica na barra inferior; oferecer abrir conteúdo em nova janela; usar a palavra "window".
- [19] A obs: ordem: App, File, Edit, Format, View, menus do app, Window, Help; About primeiro; View existe mesmo com poucos itens; Show/Hide reflete o estado; Window menu mesmo com uma janela; mesmo conjunto de itens sempre.
- [20] A obs: itens de menu em Title Case, sem artigos, reticências quando pede mais dados, checkmark para estado, ícones com parcimônia.
- [21] A obs: menu de contexto: relevante, curto, consistente em todo o app, itens também na interface principal, sem atalhos exibidos, ocultar indisponíveis.
- [22] A obs: atalhos: não reaproveitar padrão (Command-B = negrito); Command-Comma = Ajustes; Command-Period = cancelar; Control-Command-F = tela cheia; Option-Command-I = inspector; Option-Command-F = ir ao campo de busca; Command-N novo; Command-Z/Shift-Command-Z.
- [23] A obs: ponteiro: aparências do sistema para botões e campos; a mão (pointing hand) é para URL; hit regions contíguas em barras; com toque, controles ocultos também no menu de contexto. Mudança 2026-10-28.
- [24] A obs: foco: efeitos do sistema; anel em campos de texto e busca, destaque em listas; não mover foco sem ação.
- [25] A obs: busca no macOS: campo no trailing da toolbar para buscar em várias colunas; busca no topo da sidebar para filtrar a sidebar; placeholder diz o que se busca; resultados ao digitar.
- [26] A obs: um lugar só para buscar; escopo visível; privacidade do histórico; Spotlight.
- [27] A obs: macOS: tab view, não segmented, para trocar vistas na área principal; tooltip em cada segmento de símbolo.
- [28] A obs: botão prominent para a ação mais provável; estilo, não tamanho; destrutivo nunca primário; reticências quando abre outra janela.
- [29] A obs: macOS: switches, checkboxes e radios no corpo da janela, nunca na toolbar ou status bar; checkbox para hierarquia.
- [30] A obs: popover: pouca informação; um por vez; nunca para aviso; macOS: pode virar painel.
- [31] A obs: sheet: tamanho razoável; painel se a entrada é repetida; deixar usar outras janelas. Mudança 2026-03-24.
- [32] A obs: alert raro; não para ação comum que se desfaz; Cancel junto do destrutivo; símbolo de cuidado só quando preciso.
- [33] A obs: painel serve para inspector; título curto; some quando o app sai do primeiro plano.
- [34] A obs: modal só com benefício claro, curto, saída óbvia.
- [35] A obs: cor: nunca só cor; não fixar valores das cores do sistema; no Liquid Glass, cor só no fundo do botão principal e em status; não colorir o fundo de vários controles.
- [36] A obs: Dark Mode: "Avoid offering an app-specific appearance setting"; testar as duas aparências; macOS: alguma transparência em fundos custom para desktop tinting. CONFLITO com a decisão 2 (override System/Light/Dark) e com a lua na toolbar.
- [37] A obs: macOS sem Dynamic Type; estilos: Body 13/16, Headline 13 bold, Callout 12/15, Subheadline 11/14, Title 3 15/20, Title 2 17/22, Title 1 22/26, Large Title 26/32.
- [38] A obs: SF Symbols: modos de renderização conferidos por contexto; animações com propósito; símbolos custom com rótulo.
- [39] A obs: ícone do app em camadas, formato Icon Composer; vetores; claro, escuro, tinted; centro sem cortes. Mudança 2026-10-28.
- [40] A obs: acessibilidade: contraste mínimo, cores do sistema, não só cor, VoiceOver, teclado só, Switch Control, evitar elementos com tempo.
- [41] A obs: movimento opcional e breve; evitar em interações frequentes.
- [42] A obs: layout macOS: evitar controles ou informação crítica no fundo da janela; separar controles de conteúdo.
- [43] A obs: loading: mostrar algo cedo; deixar fazer outra coisa enquanto espera.
- [44] A obs: feedback: status integrado à interface; alert só para crítico e acionável; avisar perda irreversível; dizer por que um comando não pode rodar.
- [45] A obs: Ajustes no macOS: item no menu do app; nunca botão de ajustes na toolbar; janela com toolbar de painéis fixa, título = painel, reabre no último painel; respeitar ajustes do sistema sem duplicá-los.
- [46] A obs: Undo/Redo no topo do Edit, Command-Z e Shift-Command-Z; reverter várias mudanças de uma vez.
- [47] A obs: arrastar: para o Finder; de janela inativa; desfazer; mudar ponteiro conforme a operação.
- [48] A obs: IA generativa: dizer onde há IA; limites claros; pedir permissão antes de tarefa irreversível; fácil refinar e reverter; tempo de processamento; feedback sobre a resposta; funcionar sem o recurso.
- [49] A obs: privacidade: pedir só o que precisa, no momento do uso, com texto claro; processar no aparelho; macOS: Developer ID e sandbox.
- [50] A obs: tab bar é navegação, com rótulos, sem ocultar abas (vale para o layout de 390 px).
- [51] A obs: scroll edge effect: preferir automático; só sob elementos flutuantes; um por vista.
- [52] A obs: notificação concisa; erro vai em alert, não em notificação; sem dados sensíveis.
- [53] A obs: Time Sensitive só para o que importa agora.
- [54] A obs: escrita: próximo passo em telas vazias; erros claros; capitalização consistente.
- [55] A obs: restaurar o estado ao reabrir: janelas, posição, rolagem.
- [56] A obs: salvar e restaurar contexto; terminar tarefas iniciadas em segundo plano.
- [57] A obs: macOS: outline view para hierarquia; colunas redimensionáveis.
- [58] A obs: reter expansão no outline; busca em outline longo.
- [59] A obs: progresso determinado quando possível; deixar parar; spinner do macOS sem rótulo.
- [60] A obs: tooltips: 60 a 75 caracteres, sentence case, sem repetir o nome do controle.
- [61] A obs: pull-down: comandos ligados à ação; destrutivo pede confirmação.
- [62] A obs: pop-up: lista plana de opções exclusivas com valor atual visível.

## Achados da auditoria (findings, read-only)
- WIN 30, CMD 34, VIS 32, INT 55 = 151 achados. P0: WIN-01,02,03,09; CMD-01..06,08,09,12,13,18,25; VIS-01,09,11; INT-01,06,12.
- Conflitos registrados nos findings: WIN-01 (marca na toolbar), WIN-05 (Run vs Enviar, uma ênfase), WIN-09 (trilho 52), WIN-23 (busca vs paleta), WIN-30 (status bar), CMD-24 (modal só paleta), VIS-09 (tertiaryLabel 1,9:1 vs 4,5:1), VIS-10 (acento do sistema vs marca), VIS-16 (escala tipográfica), INT-07 (44 px por largura vs por entrada), INT-12 (seleção em acento).
- VIS-03 mediu: vidro web com alpha .78 claro e .82 escuro mantém 7:1 no pior fundo; .5 a .56 cai para 2,6 a 4,9:1. [inf: vale como receita do mockup, não do nativo].

## Fontes externas (63 a 127)
Correção de ids da seção abaixo: 114 SOTU WWDC26; 115 sessão 289; 116 sessão 250; 117 NN/g; 118 e 119 Oakley; 120 MacRumors 2025; 121 Mayo; 122 OSXDaily; 123 Cloudship; 124 Apple Support Aparência; 125 MacStories; 126 MacRumors 2026; 127 Verge.
- [63-66] A obs: WWDC25 219/356/310/323: vidro adapta tint e faixa dinâmica para legibilidade; remover fundos de toolbars custom; agrupar por função e frequência; tint só na ação principal; scroll edge no lugar de divisores; toolbar agrupada; inspector edge-to-edge; prominence no AppKit; busca top-trailing no Mac; concentricidade.
- [67-95] A obs: APIs nativas: NavigationSplitView, inspector, toggleFullScreen (item no View), SceneStorage, NSWindowRestoration, Icon Composer, SF Symbols (7.000+, 9 pesos), searchable, NSSearchToolbarItem (colapsa em botão), glassEffect (macOS 26), Settings scene (habilita item e atalho), applicationDockMenu, Commands/CommandMenu/CommandGroup, backgroundExtensionEffect (uma instância), NSToolbar (personalizável), NSSplitViewItem (accessories), navigationSubtitle/NSWindow.subtitle, NSDockTile (selo), contextMenu, KeyboardShortcut, accessibilityReduceTransparency, colorSchemeContrast, accessibilityDisplayShouldReduceTransparency.
- [96-104] A obs: WindowGroup (várias janelas, abas), OpenWindowAction, NSImage com accessibilityDescription, symbolRenderingMode, scrollEdgeEffectStyle(_:for:), NSDocumentController (Open Recent sem NSDocument), dropDestination, UserNotifications, glassProminent.
- [105-111] A obs: MDN: backdrop-filter Baseline 2024 (Safari 18); prefers-reduced-transparency só Chromium (experimental) -> mockup precisa de chave manual também; prefers-contrast e forced-colors Baseline high; light-dark() Baseline high 2026-11-13; color-scheme.
- [112] A obs: WCAG 2.2 (REC 2024-12-12): 1.4.3 4,5:1; 1.4.6 7:1 AAA; 1.4.11 3:1 para componentes; 2.5.8 alvo 24x24 CSS px.
- [113] A obs: Media Queries 5 define prefers-reduced-transparency; rascunho.
- [114-116] A obs: WWDC26: macOS 27 muda o alvo: sidebars até as bordas (não mais flutuante inset), ícones da sidebar com accent do app, raio de janela único, toolbar uniforme quando conteúdo rola por baixo (scroll edge hard com título), slider de vidro clear a tinted, show borders no macOS 27, ícones de menu ocultos por padrão, fim do opt-out com Xcode 27. MUDA recomendações de sidebar (VIS/WIN que pedem sidebar flutuante inset) e de cor dos ícones da sidebar.
- [117-125] B/C contrário: NN/g (iOS) legibilidade, alvos; Oakley: campos sem demarcação, Reduce Transparency quebrado 26.1-26.2; MacRumors: branco sobre branco; Mayo: toolbars cinza sobre cinza; OSXDaily: toggles de acessibilidade falharam no 26.1; Cloudship: corrigido no 26.3 [relato, C]. Apple respondeu com Tinted (26.1) [126 Apple Support] e slider (27) [114].
- [128] C: The Crit mediu barra de menus do macOS 2,9 a 3,8:1 sobre fundo claro; 5,2:1 com Reduzir Transparência + Aumentar Contraste; chama o macOS 26.2 de "Sequoia" (erro), por isso C.
- [129-132] A: branding (logo só quando essencial), gauges (estilo contínuo, rótulo com extremos), voiceover (rótulos em todos os elementos), gestures (macOS: alvo maior, não controle maior). Saturação: as últimas 5 fontes (128 a 132) não mudaram a resposta.
- Alvo de versão [inf]: hoje (2026-12-03) a HIG já reflete o macOS 27; o pedido falava em Liquid Glass do 26. Recomendo projetar para a HIG atual: sidebar até as bordas em vez de flutuante inset; o resto do 26 segue válido.
- [125] B contraponto: MacStories acha Finder legível e grupos de botões úteis.
- [126-127] B: MacRumors e Verge confirmam o slider, sidebar edge-to-edge e ícones coloridos no 27.
- Conclusão contrária [inf]: a crítica atinge sobretudo transparência sobre conteúdo variável e falta de demarcação; o Tombolo é app de texto denso, então deve usar vidro regular, mais opaco, scroll edge hard sob a toolbar, bordas em campos, e respeitar Reduzir Transparência, Aumentar Contraste e o slider (que é do sistema). Não muda a direção (adotar o material do sistema), muda a dose.
