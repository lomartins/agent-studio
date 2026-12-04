# CMD: comandos, menus, apresentação, arquivos e sistema

Auditoria do protótipo Tombolo contra as HIG (corpus de 2026-12-03). Páginas lidas e data da última mudança:

- the-menu-bar: June 9, 2025
- menus: June 8, 2026
- menus-and-actions: sem data
- context-menus: December 5, 2023
- edit-menus: June 21, 2023
- dock-menus: sem data
- pull-down-buttons: September 14, 2022
- pop-up-buttons: October 24, 2023
- combo-boxes: sem data
- keyboards: June 9, 2025
- settings: June 10, 2024
- file-management: June 10, 2024
- undo-and-redo: sem data
- drag-and-drop: October 24, 2023
- launching: June 10, 2024
- presentation: sem data
- panels: sem data
- popovers: sem data
- sheets: March 24, 2026
- alerts: February 2, 2024
- modality: December 5, 2023
- managing-notifications: sem data
- notifications: October 24, 2023
- offering-help: December 5, 2023
- onboarding: June 10, 2024
- collaboration-and-sharing: December 5, 2023
- activity-views: sem data
- printing: sem data

Protótipo: `agent-studio/apps/macos/mockup/src/`. Prints: `shots/before/en-studio-light-1440.png`.

## Spec da barra de menus do Tombolo nativo

Ordem: Tombolo | File | Edit | View | Chat | Run | Window | Help. Chat vem antes de Run por ser mais geral (the-menu-bar:12). Símbolos na ordem ⌃⌥⇧⌘. Itens sem alvo ficam esmaecidos, nunca somem (the-menu-bar:2).

**Tombolo**: Sobre o Tombolo | Verificar Atualizações… | Ajustes… ⌘, | Chaves de API… | Serviços ▸ | Ocultar Tombolo ⌘H | Ocultar Outros ⌥⌘H | Mostrar Tudo | Encerrar Tombolo ⌘Q.

**File**: New Chat ⌘N | New Window ⇧⌘N | Open Project… ⌘O | Open Recent ▸ (projetos; Clear Menu) | Clone Repository… | Close Chat ⌘W | Close Window ⇧⌘W | Duplicate Chat | Rename Chat… | Archive Chat | Attach Files… ⇧⌘U | Export Chat as Markdown… | Page Setup… ⇧⌘P | Print Chat… ⌘P. Opção ⌥ troca Close Chat por Close All.

**Edit**: Undo ⌘Z | Redo ⇧⌘Z | Cut ⌘X | Copy ⌘C | Copy as Markdown | Paste ⌘V | Paste and Match Style ⌥⇧⌘V | Delete | Select All ⌘A | Find ▸ (Find Chats… ⌘F, Find Next ⌘G, Find Previous ⇧⌘G, Use Selection for Find ⌘E, Jump to Search Field ⌥⌘F) | Command Palette… ⌘K | Start Dictation | Emoji & Symbols ⌃⌘Space.

**View**: Show/Hide Sidebar ⌃⌘S | Show/Hide Inspector ⌥⌘I | Inspector ▸ (Changes ⌘1, Files ⌘2, Tasks ⌘3, Device ⌘4, Web ⌘5, Panel ⌘6) | Show/Hide Toolbar ⌥⌘T | Show/Hide Status Bar | Reasoning ▸ (Hidden, Collapsed, Expanded; visto) | Content Theme ▸ (10 temas; visto) | Show Context Usage | Show Kotlin Versions… | Make Text Bigger ⌘+ | Make Text Smaller ⌘- | Enter Full Screen ⌃⌘F.

**Chat**: Send ⌘↩ | Stop ⌘. | Allow Once ⌘↩ | Deny ⌘⌫ (os dois só com aprovação pendente; ⌘↩ vale Send quando não há) | Retry | Edit and Resend | Fork from Here | Restore to Checkpoint… | Pin/Unpin | Delete… | Next Chat ⌃⇥ | Previous Chat ⌃⇧⇥ | Model ▸ | Permissions ▸ | Branch ▸ (New Branch…) | Budget…

**Run**: Run ⌘R | Run Again | Stop | Target ▸ (Android, iOS, Both) | Devices… | Review Changes… | Keep All Source Changes | Revert All.

**Window**: Minimize ⌘M | Zoom | Move Chat to New Window | Merge All Windows | Bring All to Front | lista de janelas de chat em ordem alfabética.

**Help**: busca (automática) | Tombolo Help | Keyboard Shortcuts | What's New | Report an Issue….

## Atalhos finais e conflitos

| Ação | Protótipo hoje | Tabela Apple | Final |
|---|---|---|---|
| Sidebar | ⌘/Ctrl+B (ui.js:376) | ⌘B é negrito | ⌃⌘S |
| Inspector | ⌘/Ctrl+⇧+B | ⌥⌘I é inspector | ⌥⌘I |
| Paleta | ⌘/Ctrl+K (ui.js:375) | não listado | ⌘K (alternativa ⇧⌘P) |
| Buscar chats | '/' (ui.js:377) | ⌘F, ⌥⌘F | ⌘F; '/' extra fora de campo |
| Ajustes | ⌘/Ctrl+, (views.js:352) | ⌘, | ⌘, (ok) |
| Renomear | F2 (ui.js:378) | não listado; Finder usa Return | Return na linha; item no menu |
| Allow/Deny | y/n sem modificador (views.js:369) | n/a | ⌘↩ / ⌘⌫; Return/Esc no cartão |
| Enviar | Enter (chat.js:214) | n/a | Return; ⌘↩ opcional |
| Parar | nenhum | ⌘. cancela operação | ⌘. |
| Run | nenhum | n/a | ⌘R |
| Novo chat | nenhum | ⌘N | ⌘N |
| Fechar | Esc fecha página (views.js:353) | ⌘W | ⌘W; Esc só fecha popover/paleta |

## Mapa de ações da janela para o menu

| Controle hoje | Item de menu |
|---|---|
| Seletor de projeto (views.js:20) | File ▸ Open Project…, Open Recent |
| Pílula de branch | Chat ▸ Branch ▸ |
| Pílula Kotlin | View ▸ Show Kotlin Versions… |
| Busca ⌘K | Edit ▸ Command Palette… ⌘K |
| Run e alvo | Run ▸ Run, Target ▸ |
| Lua | View ▸ Content Theme ▸ (aparência do sistema não é nossa) |
| Globo | Ajustes ▸ General (idioma do sistema) |
| Botão inspector | View ▸ Show/Hide Inspector |
| Trilho Chats, Docs, Bots | View ▸ Sidebar ▸ (Chats ⌘1…) ou Window ▸ Bots |
| Varinha demo | Menu Debug, só build de demo |
| Setup | Help ▸ Set Up Tombolo… |
| Ajustes | Tombolo ▸ Ajustes… ⌘, |
| New chat | File ▸ New Chat ⌘N |
| Composer: modelo, permissões, branch, orçamento | Chat ▸ Model, Permissions, Branch, Budget… |
| Send | Chat ▸ Send |
| Allow Once, Deny, Allow Always | Chat ▸ Allow Once, Deny; Allow Always só em Ajustes ▸ Approvals (decisão duradoura) |
| Keep, Revert, Review | Run ▸ Keep All Source Changes, Revert All, Review Changes… |
| Checkpoint | Chat ▸ Restore to Checkpoint… |
| Barra de status: contexto, bots | View ▸ Show Context Usage; Window ▸ Bots |
| Inspector: abas | View ▸ Inspector ▸ |

## Menus de contexto

| Alvo | Itens, em ordem | Também em |
|---|---|---|
| Linha de chat | Rename, Pin, Duplicate, Archive, Delete | File, Chat, ⋯ da linha |
| Mensagem | Copy, Edit and Resend ou Retry, Fork from Here, Copy as Markdown | Edit, Chat |
| Arquivo | Open, Reveal in Finder, Copy Path, Quick Look, Keep, Revert File | File, Run, barra de espaço |
| Card de build | Copy Log, Rerun | Edit, Run |
| Texto selecionado | menu do sistema | n/a |

## Presentation: quando usar o quê

| Situação | Componente | Motivo |
|---|---|---|
| Aprovar permissão do agente | Cartão inline + notificação | Não bloqueia outros chats (modality:1) |
| Apagar chat, Revert, Keep, mover | Sem alerta, com Undo | alerts:3 |
| Descartar mudanças não commitadas, apagar projeto, apagar chave | NSAlert destrutivo, Cancel padrão | alerts:14 |
| Custo, orçamento, versões Kotlin | Popover | popovers:1 |
| Inspector | Painel fixo na janela | panels:2 |
| Ajustes | Janela de Ajustes | settings:9 |
| Abrir, clonar, exportar, imprimir | Sheet do sistema | file-management:5 |
| Paleta ⌘K | Único modal próprio (regra da Luisa) | ver CMD-24 |

## Dock, notificações e ajuda (spec)

- Dock menu: New Chat | New Window | chats ativos com estado | Stop Current Run | Open Recent ▸. Selo = chats aguardando aprovação ou resposta.
- Notificações: aprovação pendente (Time Sensitive, ações Deny e Allow Once com autenticação), chat concluído (Active, ação Review Changes), nenhuma para erros.
- Ajuda: help tags ≤75 caracteres em todo botão só de ícone; Help menu com Keyboard Shortcuts; 3 dicas contextuais.

## Achados

### CMD-01 Sem barra de menus; comandos só na janela
- **Regra:** "Provide app-specific menus for custom commands." https://developer.apple.com/design/human-interface-guidelines/the-menu-bar#App-specific-menus (`the-menu-bar:10`)
- **Situação:** Só nativo
- **Evidência:** A janela simulada só tem toolbar (agent-studio/apps/macos/mockup/src/js/views.js:15-30), trilho (views.js:33-38) e paleta (js/areas.js:204-222). Nenhum comando tem lugar fora da janela; print en-studio-light-1440.png não mostra barra de menus.
- **Mudança proposta:** App nativo com barra de menus completa (spec na seção 'Spec da barra de menus'): Tombolo, File, Edit, View, Chat, Run, Window, Help. Toda ação da UI vira item; a paleta ⌘K passa a ser atalho para os mesmos comandos, nunca o único caminho. No protótipo, opcional: faixa de 24 px com os títulos acima da janela só para documentar.
- **Prioridade:** P0
- **Esforço:** G

### CMD-02 Menu do app: About primeiro, Settings…, Hide, Quit
- **Regra:** "Display the About menu item first." https://developer.apple.com/design/human-interface-guidelines/the-menu-bar#App-menu (`the-menu-bar:6`)
- **Situação:** Só nativo
- **Evidência:** About hoje é a seção 'About' dentro da página de ajustes (i18n sec_about; views.js:206 SETS). Não existe Hide/Hide Others/Quit.
- **Mudança proposta:** Menu Tombolo: Sobre o Tombolo (primeiro), separador, Ajustes… ⌘, , separador, Serviços, separador, Ocultar Tombolo ⌘H, Ocultar Outros ⌥⌘H, Mostrar Tudo, separador, Encerrar Tombolo ⌘Q. Itens de app opcionais depois de Ajustes: Verificar Atualizações…, Chaves de API… (abre o painel Modelos).
- **Prioridade:** P0
- **Esforço:** M

### CMD-03 File: New Chat, Open Project…, Open Recent, Close, Export, Print
- **Regra:** "Use app menus and keyboard shortcuts to give people convenient ways to create and open documents." https://developer.apple.com/design/human-interface-guidelines/file-management#Creating-and-opening-files (`file-management:1`)
- **Situação:** Falta
- **Evidência:** Open folder… e Clone repository… só mostram toast 'demoOnly' (agent-studio/apps/macos/mockup/src/js/areas.js:227). Não há Open Recent, Close, Export nem Print. 'New chat' existe só na barra lateral e na paleta (areas.js:207).
- **Mudança proposta:** File: New Chat ⌘N; New Window ⇧⌘N; Open Project… ⌘O (NSOpenPanel só pastas); Open Recent ▸ (últimos 10 projetos + Clear Menu); Clone Repository…; Close Chat ⌘W (fecha a janela se for a última aba); Close Window ⇧⌘W; Duplicate Chat; Rename Chat…; Move Chat to Archive; Export Chat as Markdown…; Page Setup e Print… ⌘P (imprime a transcrição). Sem Save: autosave (ver CMD-27).
- **Prioridade:** P0
- **Esforço:** M

### CMD-04 Edit: Undo/Redo no topo, Find, Delete e composer como campo de texto padrão
- **Regra:** "Support the keyboard shortcuts defined for the standard menu items you include." https://developer.apple.com/design/human-interface-guidelines/the-menu-bar#Best-practices (`the-menu-bar:4`)
- **Situação:** Falta
- **Evidência:** Não há Undo nem Redo: 'Revert all' e 'Keep source files' (agent-studio/apps/macos/mockup/src/js/cards.js:223) são botões sem desfazer; só o delete de chat tem toast Undo (js/chat.js:95). O composer é textarea simples (chat.js:201).
- **Mudança proposta:** Edit: Undo ⌘Z e Redo ⇧⌘Z com alvo no rótulo ('Desfazer Reverter Tudo'); Cut ⌘X, Copy ⌘C, Paste ⌘V, Paste and Match Style ⌥⇧⌘V, Delete, Select All ⌘A; Find ▸ (Find… ⌘F foca a busca de chats, Find Next ⌘G, Find Previous ⇧⌘G, Use Selection for Find ⌘E); Start Dictation; Emoji & Symbols. O composer usa NSTextView para receber os itens padrão sem código extra.
- **Prioridade:** P0
- **Esforço:** M

### CMD-05 View: mostrar/ocultar com rótulo de estado e itens que hoje estão na toolbar
- **Regra:** "Ensure that each show/hide item title reflects the current state of the corresponding view." https://developer.apple.com/design/human-interface-guidelines/the-menu-bar#View-menu (`the-menu-bar:9`)
- **Situação:** Parcial
- **Evidência:** Rótulos fixos 'Show or hide the sidebar' / 'Show or hide the inspector' (i18n cmd_side, cmd_insp; areas.js:209-210). Reasoning, tema e idioma ficam em menus soltos da toolbar e do menu de mensagem (ui.js:259-261).
- **Mudança proposta:** View: Show/Hide Sidebar ⌃⌘S; Show/Hide Inspector ⌥⌘I; Inspector ▸ (Changes, Files, Tasks, Device, Web, Panel, com ⌘1 a ⌘6 se couber); Show/Hide Toolbar ⌥⌘T; Show/Hide Status Bar; Reasoning ▸ (Hidden, Collapsed, Expanded, com visto); Content Theme ▸ (os 10 temas, com visto); Make Text Bigger/Smaller ⌘+ ⌘-; Enter Full Screen ⌃⌘F. O rótulo alterna entre Show e Hide conforme o estado real.
- **Prioridade:** P0
- **Esforço:** M

### CMD-06 Menus do domínio: Chat e Run, em ordem do geral ao específico
- **Regra:** "Aim to list app-specific menus in order from most to least general or commonly used." https://developer.apple.com/design/human-interface-guidelines/the-menu-bar#App-specific-menus (`the-menu-bar:12`)
- **Situação:** Falta
- **Evidência:** Ações do domínio estão espalhadas: Send (chat.js:206), retry/fork/edit (ui.js:246-262), pin/archive/delete (ui.js:264-271), Run e alvo (views.js:25), aprovações (cards.js:102), checkpoints (chat.js:121-124).
- **Mudança proposta:** Entre View e Window, nesta ordem, dois menus de domínio. Chat: Send ⌘↩, Stop ⌘. , Allow Once ⌘↩ e Deny ⌘⌫ (ativos só com aprovação pendente), Retry, Edit and Resend, Fork from Here, Restore to Checkpoint…, Pin, Archive, Delete, Next Chat ⌃⇥, Previous Chat ⌃⇧⇥, e submenus Model, Permissions e Branch. Run: Run ⌘R, Run Again, Stop, Target ▸ (Android, iOS, Both), Devices…, Review Changes…, Keep All Source Changes, Revert All. Itens sem alvo ficam esmaecidos e continuam no menu (the-menu-bar:2).
- **Prioridade:** P0
- **Esforço:** G

### CMD-07 Window e Help completos, mesmo com uma janela só
- **Regra:** "Provide a Window menu even if your app has only one window." https://developer.apple.com/design/human-interface-guidelines/the-menu-bar#Window-menu (`the-menu-bar:13`)
- **Situação:** Falta
- **Evidência:** Prototype tem uma só janela; i18n não tem Window nem Help; botão ? inexistente.
- **Mudança proposta:** Window: Minimize ⌘M, Zoom, Move Chat to New Window, Merge All Windows, Bring All to Front e lista de janelas abertas em ordem alfabética (uma por chat destacado); a paleta e a janela de Ajustes não entram na lista. Help: campo de busca (automático), Tombolo Help, Keyboard Shortcuts, What's New, Report an Issue…, separador antes dos extras.
- **Prioridade:** P1
- **Esforço:** M

### CMD-08 Mapa de cobertura: toda ação da UI tem item de menu
- **Regra:** "Provide app-specific menus for custom commands." https://developer.apple.com/design/human-interface-guidelines/the-menu-bar#App-specific-menus (`the-menu-bar:10`)
- **Situação:** Falta
- **Evidência:** Auditoria de ações: toolbar (projeto, branch, Kotlin, busca, Run, alvo, lua, globo, inspector), trilho (Chats, Docs, Bots, varinha demo, Setup, Ajustes), composer (modelo, permissões, branch, orçamento, Send), cards (Allow/Deny, Keep/Revert), barra de status (contexto, bots). Nenhuma tem item de menu hoje.
- **Mudança proposta:** Tabela da seção 'Mapa de ações' abaixo: cada controle da janela mapeado a um item de menu. Pendências sem menu equivalente hoje: Kotlin pill (View ▸ Show Kotlin Versions…), medidor de contexto (View ▸ Show Context Usage), bots ativos (Window ▸ Bots), varinha demo (só no build de demo, menu Debug oculto na versão final).
- **Prioridade:** P0
- **Esforço:** M

### CMD-09 ⌘B (sidebar) colide com negrito; usar ⌃⌘S e ⌥⌘I
- **Regra:** "In general, don’t repurpose standard keyboard shortcuts for custom actions." https://developer.apple.com/design/human-interface-guidelines/keyboards#Standard-keyboard-shortcuts (`keyboards:3`)
- **Situação:** Falta
- **Evidência:** agent-studio/apps/macos/mockup/src/js/ui.js:376 liga ⌘/Ctrl+B para sidebar e ⇧⌘B para inspector. A tabela da Apple lista ⌘B como Boldface; ⌥⌘I é Display an inspector window.
- **Mudança proposta:** Sidebar ⌃⌘S (padrão Finder e Mail), Inspector ⌥⌘I. Remover ⌘B e ⇧⌘B. Se o composer aceitar Markdown, ⌘B passa a negrito só no composer. Atualizar dicas em views.js:28/69 e areas.js:209-210.
- **Prioridade:** P0
- **Esforço:** P

### CMD-10 Atalhos fora do padrão: ⌘K, '/', F2, y/n e Ctrl em texto
- **Regra:** "Define custom keyboard shortcuts for only the most frequently used app-specific commands." https://developer.apple.com/design/human-interface-guidelines/keyboards#Custom-keyboard-shortcuts (`keyboards:4`)
- **Situação:** Parcial
- **Evidência:** ⌘/Ctrl+K abre paleta (ui.js:375, modal); '/' foca busca sem modificador (ui.js:377); F2 renomeia (ui.js:378); 'y' e 'n' aprovam e negam sem modificador (views.js:369-371); dicas escritas '⌘/Ctrl+Shift+B' (views.js:28) em vez de ⇧⌘B; sem ⌘Enter nem ⌘. .
- **Mudança proposta:** Tabela final de atalhos (seção abaixo). ⌘K fica (não consta na tabela da Apple, é convenção de paleta; alternativa ⇧⌘P); ⌘F busca chats e ⌥⌘F salta ao campo da toolbar (padrão da Apple); '/' só como extra fora de campo; F2 vira Return na linha selecionada (padrão Finder) e item Rename… no menu; y/n globais saem, entram ⌘↩ Allow Once e ⌘⌫ Deny + Return/Esc no cartão focado; ⌘. para Stop; Run em ⌘R; ordem dos modificadores ⌃⌥⇧⌘ e símbolos nas dicas; remover 'Ctrl' na versão nativa.
- **Prioridade:** P1
- **Esforço:** P

### CMD-11 Return envia, ⇧Return quebra linha, ⌘Return também envia
- **Regra:** "Respect standard keyboard shortcuts." https://developer.apple.com/design/human-interface-guidelines/keyboards#Best-practices (`keyboards:2`)
- **Situação:** Parcial
- **Evidência:** js/chat.js:214: Enter envia, Shift+Enter quebra linha, composição IME respeitada (e.isComposing). ⌘Enter não faz nada.
- **Mudança proposta:** Manter Return (como Mensagens). Adicionar ⌘↩ como atalho de Send no menu Chat para quem prefere Return = nova linha (preferência em Ajustes ▸ Chat). Conflito evitado: ⌘↩ não é atalho padrão do sistema.
- **Prioridade:** P2
- **Esforço:** P

### CMD-12 Ajustes: janela própria por ⌘, com painéis na toolbar, não página na janela principal
- **Regra:** "Include a settings item in the [App menu](https://developer.apple.com/design/human-interface-guidelines/the-menu-bar#App-menu)." https://developer.apple.com/design/human-interface-guidelines/settings#macOS (`settings:9`)
- **Situação:** Parcial
- **Evidência:** ⌘, funciona (agent-studio/apps/macos/mockup/src/js/views.js:352), mas Ajustes é uma página que substitui a transcrição (views.js:206), com botão Done/Esc e âncoras em chips (setnav). Engrenagem no trilho (views.js:37) e na toolbar em telas estreitas.
- **Mudança proposta:** Nativo: Settings scene (SwiftUI Settings) aberta por Tombolo ▸ Ajustes… ⌘, ; toolbar fixa não personalizável com painéis General, Models, Budget, Approvals, Appearance, Notifications; título da janela = nome do painel; minimizar e zoom esmaecidos; reabrir no último painel. Remover a engrenagem do trilho no desktop (mantém na barra de abas abaixo de 720 px, onde não há menu).
- **Prioridade:** P0
- **Esforço:** M

### CMD-13 Lua e globo na toolbar duplicam ajustes do sistema
- **Regra:** "Respect people’s systemwide settings and avoid including redundant versions of them in your custom settings area." https://developer.apple.com/design/human-interface-guidelines/settings#Best-practices (`settings:5`)
- **Situação:** Falta
- **Evidência:** views.js:26-27 mostra lua (menu de 10 temas) e globo (4 idiomas) na toolbar; areas.js:235-237; paleta repete cada tema e idioma (areas.js:218-219).
- **Mudança proposta:** Remover os dois botões da toolbar. Claro/escuro segue o sistema (decisão do brief); os 10 temas viram 'Content Theme' em Ajustes ▸ Appearance e em View ▸ Content Theme; opção 'Janela pintada pelo tema (legado)' em Appearance. Idioma: o macOS define idioma por app em Ajustes do Sistema ▸ Geral ▸ Idioma e Região; Ajustes ▸ General mostra o idioma atual com botão que abre esse painel, sem seletor próprio. No protótipo web manter o seletor apenas dentro de Settings.
- **Prioridade:** P0
- **Esforço:** P
- **Conflito com DESIGN.md:** Brief diz que temas pintam só o conteúdo: compatível. Idioma próprio: web precisa do seletor; nativo usa o do sistema.

### CMD-14 Orçamento do composer abre a página de Ajustes
- **Regra:** "When possible, prefer letting people modify task-specific options without going to your settings area." https://developer.apple.com/design/human-interface-guidelines/settings#Task-specific-options (`settings:7`)
- **Situação:** Falta
- **Evidência:** chat.js:204 liga o chip 'Budget' a data-act=settings (navega para Ajustes ▸ Budget), tirando a pessoa do chat.
- **Mudança proposta:** Chip Budget abre popover ancorado com interruptor e valor (stepper ou campo numérico) e link 'Mais em Ajustes'. Opção por tarefa fica no ponto de uso; padrão global continua em Ajustes ▸ Budget.
- **Prioridade:** P1
- **Esforço:** P

### CMD-15 Seletores do composer: modelo, permissões e branch são pop-up buttons
- **Regra:** "Use a pop-up button to present a flat list of mutually exclusive options or states." https://developer.apple.com/design/human-interface-guidelines/pop-up-buttons#Best-practices (`pop-up-buttons:1`)
- **Situação:** Parcial
- **Evidência:** js/chat.js:201-204: menuTrig com ícone, rótulo 'Model' e valor; abrem listas com um item marcado (MENUS.model/perm/branch, chat.js:225-233). Já mostram o valor atual (pop-up-buttons:3), mas o menu de modelo tem 3 grupos com notas e preço, e o de branch mistura 'New branch' (comando).
- **Mudança proposta:** Modelo e Permissões: NSPopUpButton/Picker estilo menu (lista plana de opções excludentes, valor atual no rótulo, visto no item). Agrupar modelos com separadores e cabeçalhos curtos; remover notas longas para um popover de detalhes de custo. Branch: pop-up com 'New Branch…' após separador (opção custom, pop-up-buttons:5). Orçamento: popover (CMD-14), não combo box. Combo box só se um dia houver ID de modelo livre digitável (combo-boxes:1).
- **Prioridade:** P1
- **Esforço:** M

### CMD-16 Seletor de projeto: pop-up button; Open/Clone são comandos do menu File
- **Regra:** "Use a pop-up button to present a flat list of mutually exclusive options or states." https://developer.apple.com/design/human-interface-guidelines/pop-up-buttons#Best-practices (`pop-up-buttons:1`)
- **Situação:** Parcial
- **Evidência:** views.js:20 menuTrig 'project' com pasta e nome; MENUS.project (areas.js:226-228) mistura projeto atual (marcado), Open folder…, Clone… e Show project files.
- **Mudança proposta:** Pop-up com lista plana dos projetos recentes (visto no atual), separador, Open Project… e Clone Repository… (mesmos itens do menu File). 'Show project files' sai (ação do inspector, View ▸ Inspector ▸ Files).
- **Prioridade:** P1
- **Esforço:** P

### CMD-17 Botão dividido Run: pull-down para alvo e comandos
- **Regra:** "Use a pull-down button to present commands or items that are directly related to the button’s action." https://developer.apple.com/design/human-interface-guidelines/pull-down-buttons#Best-practices (`pull-down-buttons:1`)
- **Situação:** Parcial
- **Evidência:** views.js:25 .runsplit: Run (ação) + chevron que abre MENUS.target (areas.js:229-234) com Android/iOS/Both marcados e 'Devices…'.
- **Mudança proposta:** SwiftUI Menu(primaryAction:) ou NSSegmentedControl de dois segmentos. Menu: alvo (itens com visto, mutuamente exclusivos, ok em pull-down por serem parte da ação), Run Again, Stop, Devices…. Rótulo do botão mostra o alvo atual (já feito: 'Android and iOS'). Mesmos itens no menu Run. Rótulo curto 'Run', ícone play.fill.
- **Prioridade:** P1
- **Esforço:** P

### CMD-18 Menu de contexto das linhas de chat: clique direito não abre nada
- **Regra:** "Support context menus consistently throughout your app." https://developer.apple.com/design/human-interface-guidelines/context-menus#Best-practices (`context-menus:3`)
- **Situação:** Falta
- **Evidência:** Não há listener contextmenu (grep js/*.js sem resultado); MENUS.chat só abre pelo botão ⋯ (ui.js:264-272). Item Rename mostra kbd F2 dentro do menu (ui.js:267).
- **Mudança proposta:** Clique direito e Control-clique abrem o menu da linha: Rename, Pin/Unpin, Duplicate, Archive/Unarchive, separador, Delete (destrutivo, vermelho, sem alerta porque há Undo, alerts:3). Ordem por frequência de uso. Todos existem também em Chat/File e no ⋯ da linha (context-menus:4). Sem atalhos mostrados no menu de contexto (context-menus:8).
- **Prioridade:** P0
- **Esforço:** P

### CMD-19 Menu de contexto de mensagens: máximo 4 itens, sem preferência de visão
- **Regra:** "Aim for a small number of menu items." https://developer.apple.com/design/human-interface-guidelines/context-menus#Best-practices (`context-menus:2`)
- **Situação:** Parcial
- **Evidência:** MENUS.msg (ui.js:256-262): Copy, Edit and resend ou Retry, Fork from here e um grupo Reasoning (3 opções) quando a mensagem tem raciocínio. Só abre pelo botão (data-mact).
- **Mudança proposta:** Clique direito: Copy, Edit and Resend (usuário) ou Retry (agente), Fork from Here, Copy as Markdown. Mover Reasoning para View ▸ Reasoning. Seleção de texto na transcrição usa o menu de edição do sistema (Copy, Look Up, Share) sem itens redundantes (edit-menus:7). Itens indisponíveis ficam ocultos no menu de contexto (context-menus:6).
- **Prioridade:** P1
- **Esforço:** P

### CMD-20 Menu de contexto de arquivos (inspector, changes, anexos) e cards
- **Regra:** "Support context menus consistently throughout your app." https://developer.apple.com/design/human-interface-guidelines/context-menus#Best-practices (`context-menus:3`)
- **Situação:** Falta
- **Evidência:** Linhas de arquivo em js/cards.js:214 (.frow) e lista do inspector têm só botões inline; cards de build, timings e aprovação não têm menu.
- **Mudança proposta:** Arquivo: Open, Reveal in Finder, Copy Path, Quick Look (barra de espaço), e para arquivo com mudança: Keep, Revert File. Card de build: Copy Log, Rerun. Card de aprovação: nenhum menu (decisão crítica, só botões). Cada item também em File, Chat ou Run; nenhum atalho exibido no menu.
- **Prioridade:** P1
- **Esforço:** P

### CMD-21 Rótulos de menu: capitalização, estado e ellipsis
- **Regra:** "To be consistent with platform experiences, use title-style capitalization." https://developer.apple.com/design/human-interface-guidelines/menus#Labels (`menus:2`)
- **Situação:** Parcial
- **Evidência:** i18n en.json: 'Show or hide the sidebar' (frase longa, estado fixo), 'Open Agent', 'Open folder…' (sem title case), 'New branch for this chat' (sem ellipsis, pede nome).
- **Mudança proposta:** Rótulos curtos em title case, sem artigos: Show Sidebar/Hide Sidebar, Open Project…, New Branch…, Edit and Resend, Fork from Here. Reticências quando há diálogo ou campo a preencher (menus:5). Mesma regra nas 4 línguas.
- **Prioridade:** P2
- **Esforço:** P

### CMD-22 Menu do Dock e selo no ícone
- **Regra:** "Make custom Dock menu items available in other places, too." https://developer.apple.com/design/human-interface-guidelines/dock-menus#Best-practices (`dock-menus:1`)
- **Situação:** Só nativo
- **Evidência:** Nenhum equivalente no protótipo; estado do agente só na barra de status (agent-studio/apps/macos/mockup/src/js/areas.js, renderStatus).
- **Mudança proposta:** Dock menu: New Chat, New Window, lista de chats ativos com estado (Running, Waiting for Approval, Needs Input) como janelas, separador, Stop Current Run (só se houver), Open Recent ▸. Tudo também no menu bar. Selo: número de chats aguardando aprovação ou resposta; zera ao abrir o chat; nunca é o único aviso (notifications:17).
- **Prioridade:** P1
- **Esforço:** M

### CMD-23 Notificações: agente terminou e aguarda aprovação
- **Regra:** "Handle notifications gracefully when your app is in the foreground." https://developer.apple.com/design/human-interface-guidelines/notifications#Best-practices (`notifications:5`)
- **Situação:** Só nativo
- **Evidência:** Sem notificações no protótipo (grep Notification vazio). Aprovações de agentes hospedados expiram e viram Denied (agent-studio/apps/macos/mockup/src/js/views.js:tickApprovals, cards.js:98-102).
- **Mudança proposta:** UserNotifications: (a) 'Aguardando aprovação' em nível Time Sensitive só enquanto o prazo do hook corre (managing-notifications:2), com ações Deny e Allow Once exigindo autenticação; texto genérico sem comando nem caminho (notifications:6,9); (b) 'Chat concluído' em nível Active, ação Review Changes; (c) erros (orçamento, OOM) são alertas na janela, não notificações (notifications:4). Em primeiro plano com o chat aberto não notifica (notifications:5). Ajustes ▸ Notifications com os três tipos (managing-notifications:5). Sem nome do app no texto (notifications:10).
- **Prioridade:** P1
- **Esforço:** M

### CMD-24 Apresentação: onde usar sheet, alert, popover e panel
- **Regra:** "Present content modally only when there’s a clear benefit." https://developer.apple.com/design/human-interface-guidelines/modality#Best-practices (`modality:1`)
- **Situação:** Parcial
- **Evidência:** Aprovação é cartão inline na transcrição (cards.js:98) e restaurar checkpoint é cartão inline (chat.js:121): correto, não modal. Paleta é o único modal (agent-studio/apps/macos/mockup/src/js/ui.js:289, aria-modal). Popover do Kotlin chip existe (views.js:186).
- **Mudança proposta:** Regra: (1) Aprovação de permissão do agente = cartão inline + notificação, nunca sheet (bloquearia outros chats). (2) Confirmação destrutiva = alert só se não houver Undo: Revert All com mudanças não commitadas, Delete Project, Clear API Key; apagar chat, Revert, Keep e arrastar têm Undo e dispensam alert (alerts:3,14). (3) Detalhes de custo, orçamento, versão Kotlin = popover (popovers:1; nunca para aviso, popovers:12). (4) Inspector e Ajustes = painel/janela própria, não sheet (sheets:11). (5) Sheet só para tarefas curtas do sistema: Open Project…, Clone Repository…, Export…, Print.
- **Prioridade:** P1
- **Esforço:** M
- **Conflito com DESIGN.md:** Regra da Luisa 'modal só para a paleta' vs sheets/alerts do sistema: recomendo manter a regra para telas do app e aceitar painéis NSOpenPanel/NSSavePanel/NSAlert como modais do sistema, com motivo: são o caminho que a Apple exige para arquivos e perda de dados.

### CMD-25 Confirmação exigida pela Apple: só ações destrutivas sem desfazer
- **Regra:** "Avoid displaying alerts for common, undoable actions, even when they’re destructive." https://developer.apple.com/design/human-interface-guidelines/alerts#Best-practices (`alerts:3`)
- **Situação:** Parcial
- **Evidência:** Delete chat: sem alert, toast Undo de 6 s (chat.js:95, ui.js:274). Revert all/Keep source files: executam direto sem Undo (agent-studio/apps/macos/mockup/src/js/cards.js:223, views.js:288-290). Restore checkpoint: cartão com Restore/Cancel (chat.js:121).
- **Mudança proposta:** Revert All e Revert File passam a empilhar no gerenciador de Undo (⌘Z) e mostrar toast Undo; se o reverter descarta trabalho manual não commitado, NSAlert destrutivo com título claro, botão 'Revert' vermelho e Cancel como padrão (alerts:13-14). Pull-down com item destrutivo pede confirmação (pull-down-buttons:5). Nenhum alert no lançamento (alerts:4).
- **Prioridade:** P0
- **Esforço:** M

### CMD-26 Abrir projeto: painel padrão, Open Recent e arrastar pasta
- **Regra:** "Use a Quick Look viewer to let people preview a file even when your app can’t open it." https://developer.apple.com/design/human-interface-guidelines/file-management#Quick-Look-previews (`file-management:5`)
- **Situação:** Falta
- **Evidência:** areas.js:227 Open folder… só mostra toast. Sem Open Recent, sem pasta no Dock.
- **Mudança proposta:** NSOpenPanel (canChooseDirectories, botão 'Open Project'); Open Recent no menu File via NSDocumentController ou lista própria com Clear Menu; soltar pasta no ícone do Dock ou na janela abre o projeto.
- **Prioridade:** P1
- **Esforço:** M

### CMD-27 Autosave e restauração dos chats
- **Regra:** "Help people be confident that their work is always preserved unless they cancel or delete it." https://developer.apple.com/design/human-interface-guidelines/file-management#Saving-work (`file-management:3`)
- **Situação:** Falta
- **Evidência:** Prefs persistem em localStorage (agent-studio/apps/macos/mockup/src/js/core.js:16-36), mas chats (S.threads, chat.js:9), chat atual, rascunho do composer (S.draft) e aba do inspector só vivem em memória.
- **Mudança proposta:** Persistir a cada mudança (SQLite ou JSON no container do app), sem item Save. Chat ▸ Restore to Checkpoint… cumpre o papel de File ▸ Revert To. Salvar também rascunho, chat atual, larguras (já em prefs) e aba do inspector. Protótipo: gravar S.threads, S.cur, S.draft em localStorage com debounce 300 ms.
- **Prioridade:** P1
- **Esforço:** M

### CMD-28 Undo/Redo para Revert all, Keep source files, mover e renomear
- **Regra:** "Place undo and redo commands in the Edit menu and support the standard keyboard shortcuts." https://developer.apple.com/design/human-interface-guidelines/undo-and-redo#macOS (`undo-and-redo:8`)
- **Situação:** Falta
- **Evidência:** cards.js:223: botões 'Revert all' (data-act=undoall) e 'Keep source files'; views.js:289 pula arquivos de build e só avisa por toast. Sem pilha de undo; Edit inexistente.
- **Mudança proposta:** Cada mutação do conjunto de mudanças registra um NSUndoManager com nome ('Revert All', 'Keep Source Files'). Edit mostra 'Undo Revert All'. Renomear 'Keep source files' para 'Keep All Source Changes' deixa claro o escopo (build fica pendente). Reverter em lote já existe (undo-and-redo:4): manter.
- **Prioridade:** P1
- **Esforço:** M

### CMD-29 Quick Look para anexos, prints e arquivos do projeto
- **Regra:** "Use a Quick Look viewer to let people preview a file even when your app can’t open it." https://developer.apple.com/design/human-interface-guidelines/file-management#Quick-Look-previews (`file-management:5`)
- **Situação:** Falta
- **Evidência:** Composer sem anexos; prints do painel de dispositivo e arquivos do inspector não têm preview (grep attach vazio).
- **Mudança proposta:** QLPreviewPanel com barra de espaço em qualquer arquivo, anexo ou print de dispositivo; item 'Quick Look' no menu de contexto e em File. Anexos no composer como chips com miniatura e botão x.
- **Prioridade:** P2
- **Esforço:** M

### CMD-30 Arrastar e soltar: arquivos no composer, chat para janela, arquivo para o Finder
- **Regra:** "Offer alternative ways to accomplish drag-and-drop actions." https://developer.apple.com/design/human-interface-guidelines/drag-and-drop#Best-practices (`drag-and-drop:2`)
- **Situação:** Falta
- **Evidência:** Sem draggable, dragstart ou drop nos js (grep). Print interact/i-drag.png refere-se a splitters, não a conteúdo.
- **Mudança proposta:** Soltar arquivos, imagens e pastas no composer anexa (feedback de destino aceito, drag-and-drop:10); arrastar linha de chat para a área vazia da tela abre nova janela (drag-and-drop:21 e Window ▸ Move Chat to New Window como alternativa, drag-and-drop:2); arrastar arquivo do inspector para o Finder copia; arrastar chat ao Finder gera .md. Menu File ▸ Attach Files… ⇧⌘U como alternativa. Undo do drop em Edit (drag-and-drop:5).
- **Prioridade:** P1
- **Esforço:** G

### CMD-31 Lançamento e restauração de estado
- **Regra:** "Restore the previous state when your app restarts so people can continue where they left off." https://developer.apple.com/design/human-interface-guidelines/launching#Best-practices (`launching:4`)
- **Situação:** Parcial
- **Evidência:** Prefs e larguras voltam (core.js:16-36); chat atual volta ao padrão t16 (chat.js:6); página 'Setup' no trilho (views.js:37).
- **Mudança proposta:** Reabrir o último projeto, janelas, chat atual, scroll, rascunho e aba do inspector (NSWindow restoration). Sem splash e sem alerta no lançamento. Run em andamento ao encerrar: Quit pede confirmação só nesse caso.
- **Prioridade:** P1
- **Esforço:** M

### CMD-32 Ajuda: Help menu, help tags e dicas por contexto
- **Regra:** "In general, avoid repeating a control’s name in its tooltip." https://developer.apple.com/design/human-interface-guidelines/offering-help#macOS-visionOS (`offering-help:13`)
- **Situação:** Parcial
- **Evidência:** data-tip custom em 23 chaves *Tip/*Help; 8 passam de 75 caracteres (demoHelp 142, andStreamHelp 157). Dicas repetem o nome: 'Show or hide the inspector (⌘/Ctrl+Shift+B)' (views.js:28).
- **Mudança proposta:** .help() nativo em todo botão só de ícone (toolbar, trilho, ⋯, copiar). Texto começa com verbo, ≤75 caracteres, sem repetir o rótulo e sem atalho (o menu mostra). Trocar as 8 dicas longas por frases curtas e mover o resto ao Help. Help menu como em CMD-07.
- **Prioridade:** P1
- **Esforço:** P

### CMD-33 Onboarding mínimo: dicas contextuais em vez de fluxo
- **Regra:** "Consider providing a collection of context-specific tips instead of a single onboarding flow." https://developer.apple.com/design/human-interface-guidelines/onboarding#Best-practices (`onboarding:2`)
- **Situação:** Parcial
- **Evidência:** Setup é destino no trilho com botão Start (i18n setupTitle/setupDone); sem dicas de ⌘K, aprovações ou Review.
- **Mudança proposta:** Sem tour. Três dicas TipKit, cada uma uma vez: ⌘K ('Busque chats, arquivos e comandos'), aprovação ('Allow Once vale só para este comando'), Review ('Mantenha ou reverta por arquivo'). Setup vira uma checklist opcional que pode ser adiada (onboarding:9); pedir permissão de notificação só na primeira aprovação pendente (onboarding:10).
- **Prioridade:** P2
- **Esforço:** M

### CMD-34 Imprimir, compartilhar e colaboração
- **Regra:** "Present a printing option only when it’s possible." https://developer.apple.com/design/human-interface-guidelines/printing#Best-practices (`printing:2`)
- **Situação:** Não se aplica
- **Evidência:** Sem Print, Share ou colaboração no protótipo; app de uso individual.
- **Mudança proposta:** File ▸ Print Chat… ⌘P e Export como PDF/Markdown ficam como P2 (printing:2: mostrar só quando houver chat aberto). Share (NSSharingServicePicker) só para o chat exportado; colaboração e activity views fora do escopo.
- **Prioridade:** P2
- **Esforço:** P

