# Tombolo e a Apple HIG: o que muda para parecer e agir como um app do macOS

Relatório da etapa R; pesquisa de 2026-12-03; corpus da HIG baixado no mesmo dia. <!-- nocite -->

## Resposta

O Tombolo hoje parece uma página web vestida de app: moldura plana e opaca, a marca no lugar do título da janela, trilho de 52 px mais sidebar, nenhuma barra de menus, mão do ponteiro em botões, nenhum menu de clique secundário e Ajustes como página dentro da janela.[7][16][19][23][45]

Para parecer e agir como um app atual do Mac, a ordem é: primeiro a moldura (material do sistema na toolbar, na sidebar e no inspector, com o conteúdo sem vidro), depois a estrutura (uma sidebar só, toolbar com título da área e no máximo três grupos), depois os comandos (barra de menus completa, atalhos padrão, menus de contexto) e por fim o acabamento (cores semânticas, SF Symbols, foco e seleção do sistema).[8][11][7][17][19][22][35][38]

O alvo é a HIG atual, que já descreve o macOS 27: o Liquid Glass do macOS 26 continua, mas a sidebar volta a ir até as bordas da janela, o vidro ficou mais opaco e a pessoa regula a transparência num controle do sistema.[114][115][126]

As críticas ao Liquid Glass são reais e medidas, mas atacam a transparência sobre fundos variáveis; para um app de texto denso como o Tombolo, isso muda a dose (vidro regular, quase opaco, borda nítida sob a toolbar) e não a direção.[117][118][128][8]

São 12 recomendações P0, 22 P1 e 8 P2; as P0 somam 2 itens grandes, 6 médios e 4 pequenos, e quase todas cabem no mockup em HTML.[7][19][8] [inferência]

Onde a HIG bate de frente com itens da Luisa (contraste 7:1, barra de status, busca na sidebar e paleta ⌘K), o relatório mantém o item dela e mostra a variante da Apple que custa pouco; onde bate com escolhas do builder (trilho de 52 px, marca na toolbar, ⌘B), segue a Apple.[16][7][22]

## 1. Resumo

- A moldura passa a ser material do sistema em claro ou escuro, e os 10 temas pintam só o conteúdo, como pede a regra de usar Liquid Glass apenas na camada de controles e navegação.[8][11]
- O vidro do Tombolo usa a variante regular, com opacidade alta o bastante para manter 7:1 no pior fundo, porque a variante clear é para mídia e porque texto sobre vidro transparente falha em contraste.[8][128][112]
- O trilho de 52 px some; a sidebar única leva o navegador de áreas no topo, a busca, Novo chat e a lista, e pode ser ocultada pelo botão, pelo menu View e por atalho.[16][17]
- A toolbar mostra o nome da área como título e o chat como subtítulo, em até três grupos, com Run como única ação de destaque no lado direito.[7][88]
- A barra de menus é emulada no mockup com App, File, Edit, View, Chat, Run, Window e Help, e cada ação da interface ganha um item de menu.[19][7]
- Atalhos seguem o padrão do Mac: ⌘, abre Ajustes, ⌥⌘I mostra o inspector, ⌃⌘F entra em tela cheia, e ⌘B deixa de ser sidebar porque é negrito.[22]
- Ajustes vira janela própria com painéis na toolbar, e a lua e o globo saem da toolbar.[45][36]
- Clique secundário abre menus de contexto em chats, mensagens e arquivos; botões usam a seta, e a mão fica só para links.[21][23]
- Seleção e foco ganham os estados do sistema, inclusive janela inativa.[24][18]
- O que só existe no app nativo (barra de menus real, menu do Dock, tela cheia, restauração, ícone em camadas, SF Symbols) fica documentado com as APIs de SwiftUI e AppKit.[79][78][69][70][72][73]

## 2. Princípios do macOS que pesam no Tombolo

- **Tela grande.** O Mac tem telas grandes, então a Apple pede menos níveis de navegação e menos modalidade; no Tombolo isso pesa no trilho mais sidebar (dois níveis para escolher um chat) e nos Ajustes que tomam a janela inteira.[1][16][45]
- **Ergonomia.** A pessoa fica sentada a uma distância fixa e usa o app por longos períodos; no Tombolo isso pede texto do transcript com contraste alto e chrome discreto, sem botões com borda competindo com o conteúdo.[1][7][129]
- **Entradas.** Teclado e ponteiro são as entradas principais, com toque como secundário; no Tombolo isso significa atalhos padrão para tudo, menus de contexto em toda lista e alvos de toque maiores sem mudar o tamanho visual dos controles.[1][22][21][132]
- **Sessões longas.** Sessões de agente duram de minutos a horas; no Tombolo o estado precisa voltar como estava ao reabrir (chat aberto, rolagem, larguras, inspector) e tarefas iniciadas devem terminar em segundo plano.[1][55][56]
- **Várias apps ao mesmo tempo.** A pessoa alterna entre o Tombolo, o Xcode, o Android Studio e o terminal; a janela precisa de estado inativo do sistema, abrir chat em nova janela e arrastar arquivos para o Finder.[1][18][47]
- **Recursos do sistema.** Barra de menus, Dock, tela cheia, arquivos e notificações são onde o Mac espera encontrar o app; no Tombolo isso vira menu Chat e Run, menu do Dock com chats em andamento, notificação quando o agente pede aprovação e Open Recent para projetos.[1][19][6][52][9]

## 3. Diagnóstico da tela atual

As capturas abaixo são o baseline sem mudanças (shots/before, 8 configurações, 0 falhas). <!-- nocite -->

![Antes, claro, desktop](../shots/before/en-studio-light-1440.png)

![Antes, escuro, desktop](../shots/before/en-studio-dark-1440.png)

![Antes, claro, celular](../shots/before/en-studio-light-390.png)

### 3.1 Janela e toolbar

- Segue: a janela tem divisores, larguras mínimas e persistência das larguras (WIN-13), como pede a página de split views.[17]
- Não segue: o título da toolbar é a marca "Tombolo", e a HIG diz que o título não deve ser o nome do app e deve ter menos de 15 caracteres (WIN-01).[7]
- Não segue: a toolbar tem 11 itens em quatro regiões de peso igual, com pílulas e bordas, quando a regra é até três grupos de símbolos sem borda (WIN-03, WIN-04, VIS-21).[7][64]
- Não segue: a toolbar tem fundo e linha próprios, e a Apple pede tirar fundos custom de barras para o material do sistema aparecer (WIN-06).[11][64]
- Não segue: não há botão para mostrar e ocultar a sidebar no lado esquerdo (WIN-02).[16][7]
- Não segue: a janela inativa e os semáforos são desenhados em HTML com cores fixas, e janelas custom devem usar as aparências do sistema para ativa e inativa (WIN-18, VIS-24).[18][35]
- Não segue: a barra de status no rodapé leva informação crítica, e a HIG pede evitar informação ou ação crítica na base da janela (WIN-30).[18][42]
- Evidência visual: no print claro de 1440 px, a toolbar é uma faixa branca opaca com linha fina, com marca, seletores de projeto e branch em pílulas com borda, pílula Kotlin, busca central com ⌘K, selo Demo âmbar, Run contornado, lua, globo e botão do inspector.[7] [inferência]

### 3.2 Sidebar e navegação

- Não segue: trilho de 52 px mais sidebar de 280 px formam duas colunas de navegação, e nenhum app padrão do macOS faz isso; a HIG descreve uma sidebar com no máximo dois níveis (WIN-09).[16][17]
- Não segue: a sidebar é opaca e encostada nas bordas sem material, e a Apple pede material do sistema em sidebars e inspector (WIN-10).[11][8]
- Correção de alvo: os findings pediam sidebar flutuante inset do macOS 26, mas no macOS 27 a sidebar volta a ir até as bordas da janela, com o conteúdo ainda correndo por trás.[115][114]
- Não segue: a sidebar não recolhe sozinha quando a janela estreita; o mockup troca por gaveta em 1052 e 1180 px (WIN-12, WIN-15).[16][17]
- Não segue: os ícones e a seleção da sidebar usam o teal da marca, e no macOS os ícones da sidebar devem seguir a cor de destaque que a pessoa escolheu no sistema (WIN-11).[16][35]
- Segue: a lista de chats tem status com ícone e texto, e a HIG pede nunca usar só cor (VIS-23).[35][40]
- Layout de 390 px: a barra inferior com cinco abas rotuladas segue a regra de tab bar com rótulos, mas isso vale para o protótipo estreito e não para o Mac (WIN-17).[50][1]

### 3.3 Menus e atalhos

- Não segue: não existe barra de menus; os comandos vivem só na toolbar e na paleta, e no Mac todo comando deve estar na barra de menus (CMD-01, CMD-08, WIN-08).[19][1][7]
- Não segue: falta o menu do app com About primeiro, Settings, Hide e Quit (CMD-02).[19]
- Não segue: faltam File (New Chat, Open Project, Open Recent, Close), Edit com Undo e Redo no topo, View com Show e Hide que refletem o estado, Window e Help, que devem existir mesmo com uma janela só (CMD-03 a CMD-07).[19][46][9]
- Não segue: ⌘B alterna a sidebar, mas ⌘B é negrito no Mac; a sidebar fica melhor em ⌃⌘S e o inspector em ⌥⌘I (CMD-09).[22]
- Parcial: ⌘K, a barra para buscar, F2 e y/n são atalhos fora do padrão; eles podem ficar, desde que não colidam com atalhos do sistema (CMD-10).[22]
- Não segue: clique secundário não abre nada em chats, mensagens ou arquivos, e a Apple pede menus de contexto curtos e consistentes com os mesmos itens visíveis na interface (CMD-18, CMD-20, INT-06).[21][23]
- Parcial: Run é um botão dividido; o pull-down deve listar alvo e comandos ligados à ação (CMD-17).[61]

### 3.4 Materiais e Liquid Glass

- Não segue: toda a moldura é plana e opaca, sem material, sem desfoque e sem vibrancy; no print escuro as bandas da toolbar, sidebar e inspector são faixas sólidas com linhas de 1 px (VIS-01).[8][11]
- Segue: o conteúdo (transcript, editor, diff) não tem vidro, e a Apple reserva o Liquid Glass para a camada funcional (VIS-02).[8][63]
- Não segue: não há efeito de borda de rolagem sob a toolbar; hoje o conteúdo é cortado seco sob o cabeçalho (VIS-05).[14][51]
- Para o macOS 27, a borda de rolagem automática vira hard quando há texto livre na barra, como o título da janela, o que dá a faixa mais opaca que um app de texto pede.[115][14]
- Parcial: os raios de canto não são concêntricos com a janela (VIS-07).[11][65]
- Medição da auditoria: vidro web com opacidade 0,78 no claro e 0,82 no escuro mantém 7:1 no pior fundo, enquanto 0,5 a 0,56 cai para 2,6 a 4,9:1 (VIS-03).[8][112] [inferência]
- Na web, backdrop-filter já é Baseline desde 2024 (Safari 18, Chrome 76, Firefox 103), então o mockup consegue emular o material.[105]

#### Contraponto: as críticas ao Liquid Glass

- A NN/g achou que a transparência do iOS 26 deixa texto difícil de ler, mistura texto sobre texto e encolhe alvos.[117]
- Howard Oakley relatou campos de texto indistinguíveis do fundo no macOS 26 e, depois, que Reduzir Transparência deixou de reduzir de forma útil no 26.1 e no 26.2.[118][119]
- O OS X Daily relatou o mesmo defeito em Reduzir Transparência e Aumentar Contraste, e a Cloudship diz que só o 26.3 corrigiu [não verificado].[122][123]
- A MacRumors criticou a sidebar de vidro branca sobre fundo branco, e Benjamin Mayo, as toolbars cinza sobre cinza do Tahoe.[120][121]
- A The Crit mediu a barra de menus do macOS entre 2,9 e 3,8:1 sobre papel de parede claro e 5,2:1 com Reduzir Transparência e Aumentar Contraste, mas o texto chama o macOS 26.2 de "Sequoia", por isso pesa pouco.[128]
- Do outro lado, a MacStories achou o Finder do Tahoe legível e os grupos de botões sempre visíveis úteis.[125]
- A Apple respondeu com a opção Tinted no macOS 26 e com o controle de transparência e um vidro mais difuso e opaco no macOS 27.[124][114][126][127]
- O que o Tombolo faz com isso: usa vidro regular quase opaco, borda de rolagem hard sob a toolbar, contorno visível em campos de texto, mede 7:1 sobre a cor composta e respeita Reduzir Transparência e Aumentar Contraste do sistema.[8][14][112][93][94] [inferência]

### 3.5 Cor, tipo e ícones

- Não segue: os tokens de cor não mapeiam para cores semânticas do sistema, e há branco puro e cores fixas no tema claro e na moldura (VIS-09, VIS-14).[35][36]
- Não segue: o teal da marca aparece em uns cinco lugares do print claro, e a HIG pede cor só no botão principal e em status quando há Liquid Glass (VIS-08).[35][63]
- Conflito: o cinza terciário do sistema mede 1,9:1, abaixo do mínimo de 4,5:1 que a Luisa fixou para texto terciário (VIS-09).[35][112]
- Parcial: a pilha de fontes chega ao SF Pro, mas faltam system-ui e a ordem certa, e os pesos 550 e 800 fogem da escala 400, 500 e 600 (VIS-15, VIS-17).[37]
- Conflito: a escala 12, 13, 14, 16, 18 e 20 px não bate com os estilos do macOS (Body 13, Title 3 15, Title 2 17, Title 1 22) (VIS-16).[37]
- Parcial: os ícones são desenhados à mão e precisam virar SF Symbols padrão, com peso igual ao do texto vizinho e rótulo de acessibilidade (VIS-19, VIS-20, VIS-22).[10][38][73]
- Não segue: o ícone do app não está em camadas nem no formato do Icon Composer (VIS-25).[39][72]
- Não segue: a marca aparece dentro da janela, e a HIG pede logo só quando essencial (VIS-26).[129]

### 3.6 Controles e feedback

- Não segue: botões usam a mão do ponteiro; no macOS, a mão é só para links (INT-01).[23]
- Não segue: Run tem preenchimento neutro e Enviar parece desativado no escuro, então nenhuma ação principal se destaca (WIN-05, INT-16).[28][7]
- Parcial: alturas de controle variam entre 24, 28, 30 e 32 px (INT-18).[40][1]
- Parcial: seletores de modelo, permissão e branch devem ser pop-up buttons com o valor atual visível (CMD-15, INT-23).[62]
- Parcial: o medidor de contexto mostra composição e não capacidade; a HIG pede rótulo com valor e extremos e estilo contínuo para faixas grandes (INT-28).[130]
- Não segue: falhas e bloqueios aparecem em toast que some em 2,6 s, e a Apple pede status integrado e alert só para o crítico (INT-32).[44][32]
- Segue: confirmação de perda de dados vem com desfazer (INT-33).[44][46]
- Parcial: âmbar tem dois sentidos (Demo e atenção) no estado do agente (INT-30).[35][44]

### 3.7 Apresentação (sheets, popovers, alerts, painéis)

- Parcial: o DESIGN.md reserva o modal só para a paleta, mas a HIG distribui os papéis: sheet para tarefa curta ligada à janela, popover para pouca informação, alert raro e só para o crítico, painel para inspector (CMD-24).[31][30][32][33][34]
- Não segue: a confirmação pedida hoje vai além do destrutivo sem desfazer; a Apple quer alert só quando a ação não pode ser desfeita (CMD-25).[32][46]
- Parcial: "Permitir uma vez" aparece como primário numa ação com efeito, e o botão destrutivo nunca deve ser o primário (INT-17).[28]

### 3.8 Arquivos e documentos

- Não segue: abrir projeto não usa o painel padrão nem Open Recent, e arrastar uma pasta não funciona (CMD-26, CMD-30).[9][47]
- Não segue: chats não têm autosave e restauração explícitos (CMD-27).[9][55]
- Não segue: Revert all, Keep source files, mover e renomear não têm desfazer (CMD-28).[46]
- Não segue: falta Quick Look para anexos e prints (CMD-29).[9]

### 3.9 Tela cheia

- Só nativo: o app deve usar a tela cheia do sistema, com ⌃⌘F, o botão verde e o item no menu View (WIN-21).[5][22]
- Parcial: o modo foco esconde sidebar e inspector juntos e restaura, o que é compatível, mas não pode substituir a tela cheia nem ter menu próprio de modos (WIN-22).[5]

### 3.10 Menu do Dock

- Só nativo: não há menu do Dock nem selo; o menu deve trazer chats em andamento e ações úteis com o app em segundo plano, repetidas em outro lugar do app (CMD-22).[6][90]

### 3.11 Busca

- Parcial: a busca é um campo central na toolbar; no macOS, a busca que cobre várias colunas fica no lado direito da toolbar e a busca da sidebar fica no topo da sidebar (WIN-23, WIN-24).[25][66]
- Parcial: a paleta não tem buscas recentes, escopos nem tokens (WIN-25).[26]
- Segue: a busca da sidebar e a paleta ⌘K cobrem o item F10 da Luisa, e a HIG pede um lugar só para buscar, o que se resolve com um só motor e duas entradas.[26] [inferência]

### 3.12 Acessibilidade

- Não segue: não há tratamento para Reduzir Transparência, Aumentar Contraste nem cores forçadas (VIS-13, INT-39).[11][93][94]
- Para a moldura seguir o claro e o escuro do sistema, o mockup pode usar color-scheme e light-dark(), que já são Baseline.[111][110]
- Na web, prefers-contrast e forced-colors são Baseline, mas prefers-reduced-transparency só existe no Chromium, então o mockup precisa também de uma chave manual; a própria especificação ainda é rascunho.[107][108][106][113]
- Parcial: o texto tem bom contraste, mas bordas de controles ficam abaixo de 3:1 (INT-37), e o WCAG 2.2 pede 3:1 para componentes.[112]
- Não segue: o anel de foco é próprio, as listas usam anel em vez de destaque de linha e Tab percorre linha por linha (INT-10, INT-11, INT-14).[24][22]
- Não segue: a seleção não tem estados ativo, em foco e inativo (INT-12, INT-13).[24][18]
- Não segue: rótulos de VoiceOver ficam em inglês nos outros idiomas e o inspector mostra status só por cor (INT-35, INT-36), dois dos sete minors da revisão 3.[131][40]
- Parcial: tamanhos em px fixos; o macOS não tem Dynamic Type, então isso é aceitável no nativo, mas o mockup deve trocar só a unidade (INT-40, VIS-18).[37][40]
- Toque no Mac: o tamanho do controle muda pela largura da janela, e a HIG pede manter o layout e aumentar o alvo, não o controle (INT-07).[132]

### 3.13 Recursos de IA

- Segue: o app diz onde há IA e quem responde, pede aprovação antes de ações com efeito, deixa reverter e mostra custo, limites e tempo (INT-42, INT-44, INT-45, INT-48).[48]
- Parcial: faltam expectativas claras do que o agente faz e não faz, e recusas que ajudem a reformular (INT-43, INT-46).[48]
- Não segue: não há como avaliar uma resposta (INT-49).[48]
- Parcial: a fonte das afirmações aparece só em tooltip (INT-47).[48][60]
- Parcial: não fica claro o que vai para o provedor do modelo; a Apple pede explicar o uso de dados e processar no aparelho quando possível (INT-50).[49][48]
- Parcial: o selo Demo é honesto, mas só texto e âmbar (INT-51).[35][48]

## 4. Recomendações priorizadas

Esforço: P pequeno, M médio, G grande. Confiança: alta, média, baixa. <!-- nocite -->

| id | o quê | por quê (regra) | esforço | mockup ou só nativo | confiança |
|---|---|---|---|---|---|
| **P0** | | | | | |
| R01 | Moldura em vidro regular do sistema na toolbar, sidebar e inspector; conteúdo sem vidro; opacidade web 0,78 claro e 0,82 escuro (VIS-01, VIS-02, VIS-03, WIN-06, WIN-10) | Liquid Glass só na camada funcional e variante regular para texto[8][11][63] | M | mockup (emula) e nativo | alta |
| R02 | Contraste F1 medido sobre a cor composta e alternativas para Reduzir Transparência, Aumentar Contraste e cores forçadas, com chave manual (VIS-13, INT-39) | Testar com ajustes de acessibilidade; 4,5:1 e 3:1 do WCAG[11][112][106][107][108] | P | mockup | alta |
| R03 | Uma sidebar só, sem trilho; navegador de áreas no topo, busca, Novo chat, seções Fixados, Recentes, Arquivados; até as bordas (WIN-09, WIN-02) | Sidebar com até dois níveis; macOS 27 com sidebar até as bordas[16][115][17] | G | mockup | média |
| R04 | Toolbar: título = área (Chats, Agente, Bots), subtítulo = chat; três grupos; símbolos sem borda (WIN-01, WIN-03, WIN-04, VIS-21) | Título não é o nome do app, menos de 15 caracteres, até três grupos[7][88][89] | M | mockup | alta |
| R05 | Tirar lua e globo da toolbar; tema, aparência e idioma em Ajustes (CMD-13, VIS-11) | Ajustes nunca como botão na toolbar; respeitar o ajuste do sistema[45][36] | P | mockup | alta |
| R06 | Barra de menus emulada: App, File, Edit, View, Chat, Run, Window, Help, com mapa de cobertura (CMD-01 a CMD-08) | Todo comando na barra de menus; ordem padrão[19][1][7] | G | mockup (emula) e nativo | alta |
| R07 | Atalhos padrão: ⌘, Ajustes, ⌃⌘S sidebar, ⌥⌘I inspector, ⌥⌘F busca, ⌃⌘F tela cheia; ⌘B livre (CMD-09) | Não reaproveitar atalhos padrão[22] | P | mockup | alta |
| R08 | Ajustes em janela própria via ⌘, com painéis na toolbar e título = painel (CMD-12) | Ajustes no menu do app, janela com painéis[45][77] | M | mockup (emula) e nativo | alta |
| R09 | Menus de contexto em chats, mensagens, arquivos e cards (CMD-18, CMD-19, CMD-20, INT-06) | Clique secundário com itens relevantes e curtos[21][23][91] | M | mockup | alta |
| R10 | Seta em botões; mão só em links (INT-01) | Aparências padrão do ponteiro[23] | P | mockup | alta |
| R11 | Seleção com estados ativo, em foco e inativo, e janela inativa simulada (INT-12, INT-13, WIN-18) | Efeitos de foco do sistema e aparências de janela[24][18] | M | mockup | alta |
| R12 | Alert só para destrutivo sem desfazer; desfazer em Revert all, mover e renomear (CMD-25, CMD-28) | Alert raro; Undo e Redo no Edit[32][46][44] | M | mockup | alta |
| **P1** | | | | | |
| R13 | Run como único destaque da toolbar, no lado direito; Enviar como botão padrão do composer, colorido só com texto (WIN-05, INT-16, VIS-08, CMD-17) | Um só prominent no trailing; cor só na ação principal[7][28][35] | P | mockup | média |
| R14 | Busca: botão no lado direito da toolbar abre a paleta; busca da sidebar fica (WIN-23, WIN-24, WIN-25) | Busca no trailing da toolbar e no topo da sidebar[25][26][74][75] | P | mockup | média |
| R15 | Borda de rolagem hard sob a toolbar no lugar de linhas (VIS-05) | Scroll edge sob elementos flutuantes; hard com texto denso[14][51][115] | M | mockup | alta |
| R16 | Inspector como painel padrão à direita, com Show e Hide no View (WIN-14, WIN-28) | Split view com inspector; painel serve para inspector[17][68][33] | M | mockup | média |
| R17 | Janela estreita recolhe painéis em vez de gaveta; tamanho mínimo (WIN-12, WIN-15, WIN-16) | Sidebar recolhe ao estreitar; janelas redimensionáveis[16][18] | P | mockup | alta |
| R18 | Cores semânticas do sistema; teal como cor do app só quando o acento do sistema permite (VIS-09, VIS-10, VIS-14) | Não fixar cores; ícones da sidebar seguem o acento escolhido[35][16] | G | mockup | média |
| R19 | SF Symbols em todos os ícones, peso do texto vizinho, rótulos nos quatro idiomas (VIS-19, VIS-20, VIS-22) | Ícones simples e consistentes, com rótulo[10][38][131] | M | mockup (aproxima) e nativo | alta |
| R20 | Halo de foco do sistema, destaque de linha em listas, setas dentro de grupos (INT-10, INT-11, INT-14) | Foco do sistema; navegação por teclado[24][22] | M | mockup | alta |
| R21 | Papéis de apresentação: sheet, popover, alert e painel conforme a regra (CMD-24, INT-17) | Modal só com benefício claro[34][31][30][32][33] | M | mockup | média |
| R22 | Open Project com painel padrão, Open Recent, autosave, arrastar pasta e arquivos (CMD-26, CMD-27, CMD-30) | File com New, Open, Open Recent; autosave; arrastar[9][47][101][102] | G | mockup (parcial) e nativo | alta |
| R23 | Abrir chat em nova janela ou aba; restaurar chat, rolagem e painéis (WIN-19, WIN-20, CMD-31) | Abrir em nova janela; restaurar o estado ao reabrir[18][55][56][97] | M | mockup (parcial) e nativo | alta |
| R24 | Manter a barra de status, mas nada crítico só nela (WIN-30) | Evitar informação crítica na base da janela[18][42] | P | mockup | média |
| R25 | IA: limites claros, recusas úteis, avaliação da resposta, popover "O que será enviado" (INT-43, INT-46, INT-49, INT-50) | Transparência, controle e feedback em IA generativa; privacidade[48][49] | M | mockup | média |
| R26 | Medidor de contexto como capacidade ("14k de 200k"), com faixas e ícone mais texto (INT-28) | Rótulo com valor e extremos; estilo contínuo[130] | P | mockup | média |
| R27 | Erros e bloqueios ficam visíveis até a pessoa agir; âmbar com um só sentido (INT-32, INT-30) | Status integrado; alert só para o crítico[44][35] | P | mockup | alta |
| R28 | Rótulos de VoiceOver traduzidos e status do inspector com texto (INT-35, INT-36) | Rótulos em todos os elementos; nunca só cor[131][40][35] | P | mockup | alta |
| R29 | Toque: alvo maior com o mesmo controle visual (INT-07) | Aumentar o alvo, não o controle[132][112] | M | mockup | média |
| R30 | Notificações para "agente terminou" e "aguarda aprovação" (CMD-23, INT-34) | Notificações concisas, sem dados sensíveis[52][53][103] | M | só nativo | alta |
| R31 | Ícone do app em camadas no Icon Composer, com variantes clara, escura e tinted (VIS-25) | Formato do Icon Composer e camadas[39][72] | M | só nativo | alta |
| R32 | Help menu, help tags de 60 a 75 caracteres (CMD-32, INT-05) | Ajuda no Help e tooltips curtos[60][19] | P | mockup | alta |
| R33 | Composer como campo de texto padrão, com Edit funcionando e Return para enviar (CMD-04, CMD-11, INT-24) | Undo no Edit; atalhos padrão de texto[46][22] | M | mockup | média |
| R34 | Pop-up buttons para modelo, permissão, projeto e branch; stepper do orçamento (CMD-15, CMD-16, INT-23, INT-27) | Pop-up para opções exclusivas com valor visível[62][61] | P | mockup | alta |
| **P2** | | | | | |
| R35 | Pilha system-ui, pesos 400, 500 e 600, corpo do chrome em 13 px (VIS-15, VIS-16, VIS-17) | Estilos de texto do macOS[37] | P | mockup | média |
| R36 | Raios concêntricos com a janela (VIS-07) | Concentricidade[11][65][115] | M | mockup | média |
| R37 | Fundo estendido sob sidebar e inspector (VIS-06) | Background extension, uma instância por tela[82][11] | M | só nativo | baixa |
| R38 | Tela cheia do sistema; modo foco sem menu próprio (WIN-21, WIN-22) | Tela cheia pelo View e ⌃⌘F[5][69] | P | só nativo | alta |
| R39 | Menu do Dock com chats em andamento e selo; Quick Look (CMD-22, CMD-29) | Itens de alto valor no Dock; Quick Look[6][9][90] | M | só nativo | alta |
| R40 | Movimento reduzido troca animação por fade, não por corte (VIS-27) | Movimento opcional e breve[41][109] | P | mockup | alta |
| R41 | Title Case em menus e botões em inglês (CMD-21, VIS-31) | Rótulos de menu e escrita consistente[20][54] | P | mockup | alta |
| R42 | Layout de 390 px: abas com rótulos e alvos de 44 px no "⋯", "›" e Done (WIN-17) | Tab bar com rótulos; alvo de 24 px no mínimo no WCAG[50][112] | P | mockup | média |

Contagem: P0 tem 12 itens (2 G, 6 M, 4 P), P1 tem 22 (2 G, 11 M, 9 P) e P2 tem 8 (0 G, 3 M, 5 P); 32 dos 34 itens P0 e P1 cabem no mockup, e só R30 e R31 dependem do app nativo.[7][19] [inferência]

## 5. Conflitos com o DESIGN.md e o FEEDBACK-1

Regra de precedência: itens F da Luisa vencem a HIG, e a HIG vence escolhas do builder no DESIGN.md. <!-- nocite -->

| conflito | lado da Apple | item em jogo | escolha recomendada | decisão da Luisa |
|---|---|---|---|---|
| Marca "Tombolo" como título da toolbar (WIN-01, VIS-26) | Título não é o nome do app; logo só quando essencial[7][129] | DESIGN e brief (escolha do builder) | Seguir a Apple: título = área, chat no subtítulo; marca no About, no ícone e no Dock | Nenhuma obrigatória; vetar se quiser a marca na janela[7] |
| Trilho de 52 px (WIN-09) | Sidebar única até dois níveis[16][17] | DESIGN (builder) | Seguir a Apple, já adotado no STATUS | Nenhuma[16] |
| ⌘B para a sidebar (CMD-09) | ⌘B é negrito[22] | DESIGN (builder) | ⌃⌘S para sidebar e ⌥⌘I para inspector | Nenhuma[22] |
| Ajustes como página na janela (CMD-12) | Ajustes em janela própria via ⌘,[45] | DESIGN (builder) | Janela de Ajustes emulada como janela flutuante | Nenhuma[45] |
| Vidro translúcido contra 7:1 (VIS-01, VIS-03) | Material do sistema na moldura[8] | F1 (contraste) | Manter F1: opacidade alta, medir sobre a cor composta | Aceitar um vidro discreto, quase opaco[8][112] |
| Cinza terciário do sistema 1,9:1 (VIS-09) | Usar cores semânticas do sistema[35] | F1 (4,5:1 no terciário) | Manter F1: tokens próprios mais fortes, com nome semântico | Nenhuma; registrar a diferença[35][112] |
| Duas ações em destaque, Run e Enviar (WIN-05, VIS-08) | Um prominent na toolbar; cor só na ação principal[7][35] | F1 (um acento) e DESIGN (uma ênfase por tela) | Run em destaque na toolbar; Enviar em acento só quando há texto, porque é o botão padrão do composer | Confirmar que dois botões com o mesmo acento cabem em "um acento"[28] |
| Teal da marca contra acento do sistema (VIS-10, WIN-11) | Ícones da sidebar seguem o acento escolhido pela pessoa[16][35] | F1 (um acento) | Teal como cor do app quando o acento do sistema é Multicolor; senão, acento do sistema; medir F1 com todos | Aceitar que o teal some para quem escolheu outro acento[16] |
| Ajuste de aparência próprio e 10 temas (VIS-11, VIS-12) | Evitar ajuste de aparência próprio do app[36] | Decisão 2 do COMMON (override Sistema, Claro, Escuro) | Padrão Sistema; override só em Ajustes; temas só no conteúdo | Manter ou tirar o override de aparência[36] |
| Barra de status (WIN-30) | Nada crítico na base da janela[18][42] | DESIGN e brief | Manter, repetindo o crítico no subtítulo ou no inspector | Nenhuma[18] |
| Busca central, paleta ⌘K e busca da sidebar (WIN-23, CMD-24) | Busca no trailing; um lugar para buscar[25][26] | F10 (busca na sidebar e paleta) | Manter F10; o botão de busca no trailing abre a mesma paleta | Nenhuma[25] |
| 44 px por largura (INT-07) | Com toque, alvo maior e controle igual[132] | Regra do COMMON (44 px em 390 px e em pointer: coarse) | Manter 44 px em 390 px; em pointer: coarse no desktop, aumentar só a área de clique | Aceitar a troca do controle maior pela área maior[132] |
| Escala 12 a 20 px (VIS-16) | Estilos do macOS com 15, 17 e 22[37] | Regra do COMMON (escala tipográfica) | Manter a escala; usar 13 no chrome | Decidir se a escala ganha 15 e 22[37] |
| Modal só para a paleta (CMD-24) | Sheet, popover, alert e painel têm papéis próprios[34][31][30] | DESIGN (builder) | Seguir a Apple nos papéis, com modal raro | Nenhuma[34] |

Os itens F2 a F9, F11 e F12 não conflitam com a HIG: menus reais (F3) são pop-up e pull-down buttons, colunas redimensionáveis (F6) são split views e transcript sem avatares (F5) não tem regra contrária.[62][61][17] [inferência]

## 6. Só no app nativo

- **Barra de menus.** Em SwiftUI, a cena declara `.commands { }` com `CommandMenu("Chat")` e `CommandMenu("Run")` para menus novos e `CommandGroup(after: .newItem)` para entrar nos menus padrão; cada item leva `.keyboardShortcut`.[79][80][81][92]
- **Barra de menus, ordem e estado.** A ordem App, File, Edit, View, menus do app, Window e Help vem da HIG, e os itens Show e Hide devem trocar o texto conforme o estado.[19][20]
- **Ajustes.** A cena `Settings { }` liga o item Settings do menu do app e o atalho ⌘, sem código extra.[77][45]
- **Menu do Dock.** No AppKit, `applicationDockMenu(_:)` devolve um `NSMenu` com chats em andamento e ações como Novo chat; `NSDockTile.badgeLabel` mostra quantos agentes esperam aprovação.[78][90][6]
- **Tela cheia.** Janelas de `WindowGroup` já têm tela cheia; no AppKit, o item do menu View chama `toggleFullScreen(_:)` com alvo nulo, e ⌃⌘F vem de graça.[96][69][5]
- **Restauração.** Em SwiftUI, `@SceneStorage` guarda por janela o chat aberto, a aba do inspector e a rolagem; no AppKit, `NSWindowRestoration` recria as janelas e `encodeRestorableState` guarda o estado de cada uma.[70][71][115][55]
- **Janelas.** `WindowGroup` dá várias janelas e abas, e `OpenWindowAction` abre um chat numa janela nova.[96][97][18]
- **Estrutura.** `NavigationSplitView` com `.inspector(isPresented:)` dá sidebar, conteúdo e inspector com o material do sistema; no AppKit, `NSSplitViewController` com `NSSplitViewItem` de sidebar e de inspector faz o mesmo.[67][68][85][86][11]
- **Toolbar.** `NSToolbar` dá a personalização da toolbar e o menu de excesso; em SwiftUI, `ToolbarItemPlacement` posiciona os grupos, e `navigationSubtitle` ou `NSWindow.subtitle` mostram o chat sob a área.[83][84][88][89]
- **Busca.** `.searchable(placement: .toolbar)` ou `NSSearchToolbarItem` põem a busca no lado direito, e ela vira botão quando falta espaço.[74][75][25]
- **Vidro custom.** Para controles próprios, `glassEffect(_:in:)` em SwiftUI ou `NSGlassEffectView` no AppKit, agrupados em `GlassEffectContainer` ou `NSGlassEffectContainerView`; `.glassProminent` serve para o Run.[76][12][13][87][104]
- **Borda de rolagem.** `scrollEdgeEffectStyle(.hard, for: .top)` garante a faixa opaca sob a toolbar.[100][14]
- **Ícone do app em camadas.** O Icon Composer monta o ícone em camadas de Liquid Glass com variantes clara, escura e tinted a partir de um só desenho, e o Xcode o empacota.[72][39]
- **SF Symbols.** Em AppKit, `NSImage(systemSymbolName:accessibilityDescription:)` carrega o símbolo já com rótulo; em SwiftUI, `symbolRenderingMode` escolhe o modo; o app SF Symbols lista mais de 7.000 símbolos em 9 pesos.[98][99][73][38]
- **Acessibilidade do sistema.** `accessibilityReduceTransparency` e `colorSchemeContrast` em SwiftUI, e `accessibilityDisplayShouldReduceTransparency` no AppKit, avisam quando o vidro deve ficar opaco.[93][94][95]
- **Arquivos.** `NSDocumentController` dá o painel Open e o menu Open Recent mesmo sem `NSDocument`, e `dropDestination` aceita pastas e arquivos arrastados.[101][102][9]
- **Notificações.** O framework User Notifications manda os avisos de agente terminado ou à espera de aprovação.[103][52]
- **Menus de contexto.** `contextMenu(menuItems:)` aceita botões, toggles, pickers e submenus.[91][21]

## 7. Páginas da Apple consultadas

As 11 páginas pedidas pela Luisa, com a data da última mudança registrada no corpus de 2026-12-03 ("sem registro" quando a página não tem change log): <!-- nocite -->

| página | última mudança |
|---|---|
| Designing for macOS | 2026-10-28[1] |
| Toolbars | 2025-12-16[7] |
| Materials | 2025-09-09[8] |
| Adopting Liquid Glass (documentação técnica) | sem registro; lida em 2026-12-03[11] |
| Icons | 2025-06-09[10] |
| Design principles | 2026-06-08[2] |
| File management | 2024-06-10[9] |
| Going full screen | 2025-06-09[5] |
| Dock menus | sem registro; lida em 2026-12-03[6] |
| Navigation and search | sem registro; lida em 2026-12-03[3] |
| Presentation | sem registro; lida em 2026-12-03[4] |

Páginas extras da HIG lidas no corpus: <!-- nocite -->

| página | última mudança |
|---|---|
| Sidebars | 2026-06-08[16] |
| Split views | 2025-06-09[17] |
| Windows | 2025-06-09[18] |
| The menu bar | 2025-06-09[19] |
| Menus | 2026-06-08[20] |
| Context menus | 2023-12-05[21] |
| Keyboards | 2025-06-09[22] |
| Pointing devices | 2026-10-28[23] |
| Focus and selection | 2023-10-24[24] |
| Search fields | 2026-06-08[25] |
| Searching | 2026-06-08[26] |
| Segmented controls | 2023-06-21[27] |
| Buttons | 2025-12-16[28] |
| Toggles | 2024-03-29[29] |
| Popovers | sem registro; lida em 2026-12-03[30] |
| Sheets | 2026-03-24[31] |
| Alerts | 2024-02-02[32] |
| Panels | sem registro; lida em 2026-12-03[33] |
| Modality | 2023-12-05[34] |
| Color | 2025-12-16[35] |
| Dark Mode | 2024-08-06[36] |
| Typography | 2025-12-16[37] |
| SF Symbols | 2025-07-28[38] |
| App icons | 2026-10-28[39] |
| Accessibility | 2025-06-09[40] |
| Motion | 2025-09-09[41] |
| Layout | 2026-09-09[42] |
| Loading | 2025-06-09[43] |
| Feedback | sem registro; lida em 2026-12-03[44] |
| Settings | 2024-06-10[45] |
| Undo and redo | sem registro; lida em 2026-12-03[46] |
| Drag and drop | 2023-10-24[47] |
| Generative AI | 2026-06-08[48] |
| Privacy | 2023-06-21[49] |
| Tab bars | 2026-06-08[50] |
| Scroll views | 2026-06-08[51] |
| Notifications | 2023-10-24[52] |
| Managing notifications | sem registro; lida em 2026-12-03[53] |
| Writing | 2025-12-16[54] |
| Launching | 2024-06-10[55] |
| Multitasking | 2025-06-09[56] |
| Lists and tables | 2023-06-21[57] |
| Outline views | sem registro; lida em 2026-12-03[58] |
| Progress indicators | 2023-09-12[59] |
| Offering help | 2023-12-05[60] |
| Pull-down buttons | 2022-09-14[61] |
| Pop-up buttons | 2023-10-24[62] |
| Branding | 2026-09-09[129] |
| Gauges | 2022-09-23[130] |
| VoiceOver | 2025-03-07[131] |
| Gestures | 2026-10-28[132] |

Documentação técnica e sessões da Apple fora da HIG: Liquid Glass em SwiftUI e AppKit, a amostra Landmarks, as sessões 219, 356, 310 e 323 da WWDC25 e as sessões 102, 289 e 250 da WWDC26.[12][13][14][15][63][64][65][66][114][115][116]

## 8. Como foi pesquisado

**Como foi pesquisado:** modo Standard do thought42, com question.md escrito antes da busca, notes.md preenchido durante a leitura e uma entrada no ledger por fonte no momento da leitura. Foram 132 fontes de 12 domínios (A: 121, B: 6, C: 5): 66 páginas da HIG e documentos de Liquid Glass do corpus de 2026-12-03, 36 páginas de documentação de SwiftUI e AppKit lidas pelo JSON oficial, 2 páginas de produto da Apple (Icon Composer e SF Symbols), 7 sessões da WWDC com transcrição, 7 páginas do MDN, 2 documentos do W3C, 1 página de suporte da Apple e 11 críticas e análises independentes. As capturas de antes foram lidas com um modelo de visão (en-studio-light-1440, en-studio-dark-1440 e en-studio-light-390), e os achados WIN, CMD, VIS e INT da auditoria (151 no total) foram cruzados com as regras. A passagem contrária buscou críticas de usabilidade e de acessibilidade ao Liquid Glass; ela mudou a dose recomendada do vidro, não a direção. A suficiência foi checada assim: todas as sub-perguntas têm resposta; cada afirmação central tem fonte A, e as críticas têm duas ou mais fontes independentes; as últimas cinco fontes (The Crit, Branding, Gauges, VoiceOver e Gestures) não mudaram a resposta; e as datas estão no ledger. Lacunas: não houve teste num Mac real com macOS 27; a correção de Reduzir Transparência no 26.3 vem de uma fonte só; as medidas de alvos de toque nas capturas são estimativas do modelo de visão. Verificação: citecheck com mínimo de 20 fontes e 10 domínios.

## 9. O que foi aplicado

Etapa B, em 4 de dezembro de 2026. Tudo está no branch `hig-macos` do repositório agent-studio, em 11 commits locais; nada foi publicado e o `main` não mudou. Detalhes e evidências: VERIFY-HIG.md; decisões pendentes: HANDOFF-HIG.md.

![Depois, claro, desktop](../shots/after/en-studio-light-1440.png)

![Depois, escuro do sistema, desktop](../shots/after/en-studio-dark-1440-dark.png)

**Aplicado (todas as recomendações P0, R01 a R12, e as partes P0 de R14, R16, R18, R28, R32, R33 e R41):**

- A moldura da janela (barra de menus, barra de ferramentas, barra lateral, inspetor, barra de status) usa o material do sistema, claro ou escuro, e acompanha o macOS ao vivo. Os 10 temas pintam só o conteúdo. O visual da v3.1 continua em Ajustes > Aparência > Moldura da janela > Cores do tema.
- Reduzir Transparência, Aumentar Contraste e Material > Opaco deixam a moldura opaca; o contraste do vidro foi medido sobre fundo preto e branco (324 pares, 0 falhas).
- Barra de menus emulada (Tombolo, Arquivo, Editar, Visualizar, Conversa, Rodar, Demo, Janela, Ajuda), navegável por teclado.
- Atalhos da Apple: ⌘, Ajustes; ⌃⌘S barra lateral; ⌥⌘I inspetor; ⌘1, ⌘2 e ⌘3 áreas; ⌘Z desfazer; ⌘? janela de atalhos. O ⌘K da paleta ficou (F10) e o ⌘B foi liberado.
- A faixa de ícones de 52 px saiu; a barra lateral ganhou o seletor de áreas (Conversas, Agente, Bots).
- Barra de ferramentas com título da área e a conversa como subtítulo, em três grupos, com botões de símbolo sem borda. Tema e idioma saíram dela e foram para os menus Visualizar e Demo e para os Ajustes.
- Ajustes em janela própria; a janela principal fica inativa enquanto ela está aberta e quando a página perde o foco.
- Menus de contexto no clique direito (e Shift+F10) em conversas, mensagens e arquivos. Fixar, Arquivar, Renomear e Reverter têm Desfazer (⌘Z e aviso com botão Desfazer).
- Os 7 itens menores da revisão 3 foram feitos; os prints do README foram refeitos com a conversa no topo e o card "Visão ao vivo do Android" inteiro (M3).
- Da lista P1, a R13: Rodar é o único botão em destaque na barra de ferramentas.

**Verificação:** build duas vezes sem diferença; contraste em 10 temas e 2 aparências sem falhas; lint limpo; 16 capturas e 9 capturas de acessibilidade (transparência reduzida, contraste alto, cores forçadas, movimento reduzido, janela inativa) sem falhas; 162 de 162 verificações de interação em inglês e 161 de 161 em português; docs gerados duas vezes sem diferença. Duas rodadas de comparação visual corrigiram o chip do Kotlin cortado, o alinhamento do título, o chip sumido no celular, o contraste alto sem efeito e a seleção ilegível em cores forçadas.

**Em aberto:** as recomendações P1 (R14 a R34, fora as partes P0 já feitas) e P2 (R35 a R42) e os itens só nativos da seção 6. Ficaram para depois da renovação da cota semanal, em 6 de dezembro, ou para quando a Luisa decidir.

## Fontes

[1] Designing for macOS, Apple, Human Interface Guidelines, 2026-10-28, https://developer.apple.com/design/human-interface-guidelines/designing-for-macos (accessed 2026-12-03)
[2] Design principles, Apple, Human Interface Guidelines, 2026-06-08, https://developer.apple.com/design/human-interface-guidelines/design-principles (accessed 2026-12-03)
[3] Navigation and search, Apple, Human Interface Guidelines, 2026-12-03, https://developer.apple.com/design/human-interface-guidelines/navigation-and-search (accessed 2026-12-03)
[4] Presentation, Apple, Human Interface Guidelines, 2026-12-03, https://developer.apple.com/design/human-interface-guidelines/presentation (accessed 2026-12-03)
[5] Going full screen, Apple, Human Interface Guidelines, 2025-06-09, https://developer.apple.com/design/human-interface-guidelines/going-full-screen (accessed 2026-12-03)
[6] Dock menus, Apple, Human Interface Guidelines, 2026-12-03, https://developer.apple.com/design/human-interface-guidelines/dock-menus (accessed 2026-12-03)
[7] Toolbars, Apple, Human Interface Guidelines, 2025-12-16, https://developer.apple.com/design/human-interface-guidelines/toolbars (accessed 2026-12-03)
[8] Materials, Apple, Human Interface Guidelines, 2025-09-09, https://developer.apple.com/design/human-interface-guidelines/materials (accessed 2026-12-03)
[9] File management, Apple, Human Interface Guidelines, 2024-06-10, https://developer.apple.com/design/human-interface-guidelines/file-management (accessed 2026-12-03)
[10] Icons, Apple, Human Interface Guidelines, 2025-06-09, https://developer.apple.com/design/human-interface-guidelines/icons (accessed 2026-12-03)
[11] Adopting Liquid Glass, Apple Developer Documentation, 2026-12-03, https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass (accessed 2026-12-03)
[12] Applying Liquid Glass to custom views, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/applying-liquid-glass-to-custom-views (accessed 2026-12-03)
[13] NSGlassEffectView, Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nsglasseffectview (accessed 2026-12-03)
[14] ScrollEdgeEffectStyle, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/scrolledgeeffectstyle (accessed 2026-12-03)
[15] Landmarks: Building an app with Liquid Glass, Apple Developer Documentation (SwiftUI sample), 2026-12-03, https://developer.apple.com/documentation/swiftui/landmarks-building-an-app-with-liquid-glass (accessed 2026-12-03)
[16] Sidebars, Apple, Human Interface Guidelines, 2026-06-08, https://developer.apple.com/design/human-interface-guidelines/sidebars (accessed 2026-12-03)
[17] Split views, Apple, Human Interface Guidelines, 2025-06-09, https://developer.apple.com/design/human-interface-guidelines/split-views (accessed 2026-12-03)
[18] Windows, Apple, Human Interface Guidelines, 2025-06-09, https://developer.apple.com/design/human-interface-guidelines/windows (accessed 2026-12-03)
[19] The menu bar, Apple, Human Interface Guidelines, 2025-06-09, https://developer.apple.com/design/human-interface-guidelines/the-menu-bar (accessed 2026-12-03)
[20] Menus, Apple, Human Interface Guidelines, 2026-06-08, https://developer.apple.com/design/human-interface-guidelines/menus (accessed 2026-12-03)
[21] Context menus, Apple, Human Interface Guidelines, 2023-12-05, https://developer.apple.com/design/human-interface-guidelines/context-menus (accessed 2026-12-03)
[22] Keyboards, Apple, Human Interface Guidelines, 2025-06-09, https://developer.apple.com/design/human-interface-guidelines/keyboards (accessed 2026-12-03)
[23] Pointing devices, Apple, Human Interface Guidelines, 2026-10-28, https://developer.apple.com/design/human-interface-guidelines/pointing-devices (accessed 2026-12-03)
[24] Focus and selection, Apple, Human Interface Guidelines, 2023-10-24, https://developer.apple.com/design/human-interface-guidelines/focus-and-selection (accessed 2026-12-03)
[25] Search fields, Apple, Human Interface Guidelines, 2026-06-08, https://developer.apple.com/design/human-interface-guidelines/search-fields (accessed 2026-12-03)
[26] Searching, Apple, Human Interface Guidelines, 2026-06-08, https://developer.apple.com/design/human-interface-guidelines/searching (accessed 2026-12-03)
[27] Segmented controls, Apple, Human Interface Guidelines, 2023-06-21, https://developer.apple.com/design/human-interface-guidelines/segmented-controls (accessed 2026-12-03)
[28] Buttons, Apple, Human Interface Guidelines, 2025-12-16, https://developer.apple.com/design/human-interface-guidelines/buttons (accessed 2026-12-03)
[29] Toggles, Apple, Human Interface Guidelines, 2024-03-29, https://developer.apple.com/design/human-interface-guidelines/toggles (accessed 2026-12-03)
[30] Popovers, Apple, Human Interface Guidelines, 2026-12-03, https://developer.apple.com/design/human-interface-guidelines/popovers (accessed 2026-12-03)
[31] Sheets, Apple, Human Interface Guidelines, 2026-03-24, https://developer.apple.com/design/human-interface-guidelines/sheets (accessed 2026-12-03)
[32] Alerts, Apple, Human Interface Guidelines, 2024-02-02, https://developer.apple.com/design/human-interface-guidelines/alerts (accessed 2026-12-03)
[33] Panels, Apple, Human Interface Guidelines, 2026-12-03, https://developer.apple.com/design/human-interface-guidelines/panels (accessed 2026-12-03)
[34] Modality, Apple, Human Interface Guidelines, 2023-12-05, https://developer.apple.com/design/human-interface-guidelines/modality (accessed 2026-12-03)
[35] Color, Apple, Human Interface Guidelines, 2025-12-16, https://developer.apple.com/design/human-interface-guidelines/color (accessed 2026-12-03)
[36] Dark Mode, Apple, Human Interface Guidelines, 2024-08-06, https://developer.apple.com/design/human-interface-guidelines/dark-mode (accessed 2026-12-03)
[37] Typography, Apple, Human Interface Guidelines, 2025-12-16, https://developer.apple.com/design/human-interface-guidelines/typography (accessed 2026-12-03)
[38] SF Symbols, Apple, Human Interface Guidelines, 2025-07-28, https://developer.apple.com/design/human-interface-guidelines/sf-symbols (accessed 2026-12-03)
[39] App icons, Apple, Human Interface Guidelines, 2026-10-28, https://developer.apple.com/design/human-interface-guidelines/app-icons (accessed 2026-12-03)
[40] Accessibility, Apple, Human Interface Guidelines, 2025-06-09, https://developer.apple.com/design/human-interface-guidelines/accessibility (accessed 2026-12-03)
[41] Motion, Apple, Human Interface Guidelines, 2025-09-09, https://developer.apple.com/design/human-interface-guidelines/motion (accessed 2026-12-03)
[42] Layout, Apple, Human Interface Guidelines, 2026-09-09, https://developer.apple.com/design/human-interface-guidelines/layout (accessed 2026-12-03)
[43] Loading, Apple, Human Interface Guidelines, 2025-06-09, https://developer.apple.com/design/human-interface-guidelines/loading (accessed 2026-12-03)
[44] Feedback, Apple, Human Interface Guidelines, 2026-12-03, https://developer.apple.com/design/human-interface-guidelines/feedback (accessed 2026-12-03)
[45] Settings, Apple, Human Interface Guidelines, 2024-06-10, https://developer.apple.com/design/human-interface-guidelines/settings (accessed 2026-12-03)
[46] Undo and redo, Apple, Human Interface Guidelines, 2026-12-03, https://developer.apple.com/design/human-interface-guidelines/undo-and-redo (accessed 2026-12-03)
[47] Drag and drop, Apple, Human Interface Guidelines, 2023-10-24, https://developer.apple.com/design/human-interface-guidelines/drag-and-drop (accessed 2026-12-03)
[48] Generative AI, Apple, Human Interface Guidelines, 2026-06-08, https://developer.apple.com/design/human-interface-guidelines/generative-ai (accessed 2026-12-03)
[49] Privacy, Apple, Human Interface Guidelines, 2023-06-21, https://developer.apple.com/design/human-interface-guidelines/privacy (accessed 2026-12-03)
[50] Tab bars, Apple, Human Interface Guidelines, 2026-06-08, https://developer.apple.com/design/human-interface-guidelines/tab-bars (accessed 2026-12-03)
[51] Scroll views, Apple, Human Interface Guidelines, 2026-06-08, https://developer.apple.com/design/human-interface-guidelines/scroll-views (accessed 2026-12-03)
[52] Notifications, Apple, Human Interface Guidelines, 2023-10-24, https://developer.apple.com/design/human-interface-guidelines/notifications (accessed 2026-12-03)
[53] Managing notifications, Apple, Human Interface Guidelines, 2026-12-03, https://developer.apple.com/design/human-interface-guidelines/managing-notifications (accessed 2026-12-03)
[54] Writing, Apple, Human Interface Guidelines, 2025-12-16, https://developer.apple.com/design/human-interface-guidelines/writing (accessed 2026-12-03)
[55] Launching, Apple, Human Interface Guidelines, 2024-06-10, https://developer.apple.com/design/human-interface-guidelines/launching (accessed 2026-12-03)
[56] Multitasking, Apple, Human Interface Guidelines, 2025-06-09, https://developer.apple.com/design/human-interface-guidelines/multitasking (accessed 2026-12-03)
[57] Lists and tables, Apple, Human Interface Guidelines, 2023-06-21, https://developer.apple.com/design/human-interface-guidelines/lists-and-tables (accessed 2026-12-03)
[58] Outline views, Apple, Human Interface Guidelines, 2026-12-03, https://developer.apple.com/design/human-interface-guidelines/outline-views (accessed 2026-12-03)
[59] Progress indicators, Apple, Human Interface Guidelines, 2023-09-12, https://developer.apple.com/design/human-interface-guidelines/progress-indicators (accessed 2026-12-03)
[60] Offering help, Apple, Human Interface Guidelines, 2023-12-05, https://developer.apple.com/design/human-interface-guidelines/offering-help (accessed 2026-12-03)
[61] Pull-down buttons, Apple, Human Interface Guidelines, 2022-09-14, https://developer.apple.com/design/human-interface-guidelines/pull-down-buttons (accessed 2026-12-03)
[62] Pop-up buttons, Apple, Human Interface Guidelines, 2023-10-24, https://developer.apple.com/design/human-interface-guidelines/pop-up-buttons (accessed 2026-12-03)
[63] Meet Liquid Glass (WWDC25, sessão 219), Apple Developer, WWDC25, 2025-06-09, https://developer.apple.com/videos/play/wwdc2025/219 (accessed 2026-12-03)
[64] Get to know the new design system (WWDC25, sessão 356), Apple Developer, WWDC25, 2025-06-09, https://developer.apple.com/videos/play/wwdc2025/356 (accessed 2026-12-03)
[65] Build an AppKit app with the new design (WWDC25, sessão 310), Apple Developer, WWDC25, 2025-06-09, https://developer.apple.com/videos/play/wwdc2025/310 (accessed 2026-12-03)
[66] Build a SwiftUI app with the new design (WWDC25, sessão 323), Apple Developer, WWDC25, 2025-06-09, https://developer.apple.com/videos/play/wwdc2025/323 (accessed 2026-12-03)
[67] NavigationSplitView, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/navigationsplitview (accessed 2026-12-03)
[68] inspector(isPresented:content:), Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/view/inspector(ispresented:content:) (accessed 2026-12-03)
[69] NSWindow.toggleFullScreen(_:), Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nswindow/togglefullscreen(_:) (accessed 2026-12-03)
[70] SceneStorage, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/scenestorage (accessed 2026-12-03)
[71] NSWindowRestoration, Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nswindowrestoration (accessed 2026-12-03)
[72] Icon Composer, Apple Developer, 2026-12-03, https://developer.apple.com/icon-composer (accessed 2026-12-03)
[73] SF Symbols, Apple Developer, 2026-12-03, https://developer.apple.com/sf-symbols (accessed 2026-12-03)
[74] searchable(text:placement:prompt:), Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/view/searchable(text:placement:prompt:) (accessed 2026-12-03)
[75] NSSearchToolbarItem, Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nssearchtoolbaritem (accessed 2026-12-03)
[76] glassEffect(_:in:), Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/view/glasseffect(_:in:) (accessed 2026-12-03)
[77] Settings (scene), Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/settings (accessed 2026-12-03)
[78] applicationDockMenu(_:), Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nsapplicationdelegate/applicationdockmenu(_:) (accessed 2026-12-03)
[79] Commands, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/commands (accessed 2026-12-03)
[80] CommandMenu, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/commandmenu (accessed 2026-12-03)
[81] CommandGroup, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/commandgroup (accessed 2026-12-03)
[82] backgroundExtensionEffect(), Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/view/backgroundextensioneffect() (accessed 2026-12-03)
[83] NSToolbar, Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nstoolbar (accessed 2026-12-03)
[84] ToolbarItemPlacement, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/toolbaritemplacement (accessed 2026-12-03)
[85] NSSplitViewController, Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nssplitviewcontroller (accessed 2026-12-03)
[86] NSSplitViewItem, Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nssplitviewitem (accessed 2026-12-03)
[87] NSGlassEffectContainerView, Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nsglasseffectcontainerview (accessed 2026-12-03)
[88] navigationSubtitle(_:), Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/view/navigationsubtitle(_:) (accessed 2026-12-03)
[89] NSWindow.subtitle, Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nswindow/subtitle (accessed 2026-12-03)
[90] NSDockTile, Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nsdocktile (accessed 2026-12-03)
[91] contextMenu(menuItems:), Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/view/contextmenu(menuitems:) (accessed 2026-12-03)
[92] KeyboardShortcut, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/keyboardshortcut (accessed 2026-12-03)
[93] accessibilityReduceTransparency, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/environmentvalues/accessibilityreducetransparency (accessed 2026-12-03)
[94] colorSchemeContrast, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/environmentvalues/colorschemecontrast (accessed 2026-12-03)
[95] accessibilityDisplayShouldReduceTransparency, Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nsworkspace/accessibilitydisplayshouldreducetransparency (accessed 2026-12-03)
[96] WindowGroup, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/windowgroup (accessed 2026-12-03)
[97] OpenWindowAction, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/openwindowaction (accessed 2026-12-03)
[98] NSImage(systemSymbolName:accessibilityDescription:), Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nsimage/init(systemsymbolname:accessibilitydescription:) (accessed 2026-12-03)
[99] symbolRenderingMode(_:), Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/view/symbolrenderingmode(_:) (accessed 2026-12-03)
[100] scrollEdgeEffectStyle(_:for:), Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/view/scrolledgeeffectstyle(_:for:) (accessed 2026-12-03)
[101] NSDocumentController, Apple Developer Documentation (AppKit), 2026-12-03, https://developer.apple.com/documentation/appkit/nsdocumentcontroller (accessed 2026-12-03)
[102] dropDestination(for:action:isTargeted:), Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/view/dropdestination(for:action:istargeted:) (accessed 2026-12-03)
[103] User Notifications, Apple Developer Documentation (UserNotifications), 2026-12-03, https://developer.apple.com/documentation/usernotifications (accessed 2026-12-03)
[104] glassProminent, Apple Developer Documentation (SwiftUI), 2026-12-03, https://developer.apple.com/documentation/swiftui/primitivebuttonstyle/glassprominent (accessed 2026-12-03)
[105] backdrop-filter, MDN Web Docs, 2026-12-03, https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/backdrop-filter (accessed 2026-12-03)
[106] prefers-reduced-transparency, MDN Web Docs, 2026-12-03, https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-transparency (accessed 2026-12-03)
[107] prefers-contrast, MDN Web Docs, 2026-12-03, https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-contrast (accessed 2026-12-03)
[108] forced-colors, MDN Web Docs, 2026-12-03, https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/forced-colors (accessed 2026-12-03)
[109] prefers-reduced-motion, MDN Web Docs, 2026-12-03, https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion (accessed 2026-12-03)
[110] light-dark(), MDN Web Docs, 2026-12-03, https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Values/color_value/light-dark (accessed 2026-12-03)
[111] color-scheme, MDN Web Docs, 2026-12-03, https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/color-scheme (accessed 2026-12-03)
[112] Web Content Accessibility Guidelines (WCAG) 2.2, W3C, 2024-12-12, https://www.w3.org/TR/WCAG22 (accessed 2026-12-03)
[113] Media Queries Level 5, W3C CSS Working Group, 2026-12-03, https://www.w3.org/TR/mediaqueries-5 (accessed 2026-12-03)
[114] Platforms State of the Union (WWDC26), Apple Developer, WWDC26, 2026-06-08, https://developer.apple.com/videos/play/wwdc2026/102 (accessed 2026-12-03)
[115] Modernize your AppKit app (WWDC26, sessão 289), Apple Developer, WWDC26, 2026-06-08, https://developer.apple.com/videos/play/wwdc2026/289 (accessed 2026-12-03)
[116] Principles of great design (WWDC26, sessão 250), Apple Developer, WWDC26, 2026-06-08, https://developer.apple.com/videos/play/wwdc2026/250 (accessed 2026-12-03)
[117] Liquid Glass Is Cracked, and Usability Suffers in iOS 26, Nielsen Norman Group, 2025-10-10, https://www.nngroup.com/articles/liquid-glass (accessed 2026-12-03)
[118] Last Week on My Mac: Tahoe's elephant, The Eclectic Light Company (Howard Oakley), 2025-10-12, https://eclecticlight.co/2025/10/12/last-week-on-my-mac-tahoes-elephant (accessed 2026-12-03)
[119] Last Year on My Mac: Look back in disbelief, The Eclectic Light Company (Howard Oakley), 2025-12-28, https://eclecticlight.co/2025/12/28/last-year-on-my-mac-look-back-in-disbelief (accessed 2026-12-03)
[120] macOS Tahoe Review: Spotlight Shines, Liquid Glass Disappoints, MacRumors, 2025-08-01, https://www.macrumors.com/2025/08/01/macos-tahoe-review (accessed 2026-12-03)
[121] Tahoe Toolbars, Benjamin Mayo, 2025-07-30, https://bzamayo.com/tahoe-toolbars (accessed 2026-12-03)
[122] Reduce Transparency Does Not Work in macOS Tahoe 26.2 and 26.1?, OS X Daily, 2025-11-04, https://osxdaily.com/2025/11/04/reduce-transparency-does-not-work-in-macos-tahoe-26-1 (accessed 2026-12-03)
[123] macOS Tahoe's Liquid Glass and the death of consistency, Cloudship, 2026-03-10, https://cloudship.co.uk/blog/macos-tahoe-liquid-glass (accessed 2026-12-03)
[124] Change Appearance settings on Mac (macOS 26), Apple Support, 2026-12-03, https://support.apple.com/guide/mac-help/change-appearance-settings-mchlp1225/26/mac/26 (accessed 2026-12-03)
[125] macOS 26 Tahoe: The MacStories Review (p. 2), MacStories, 2025-09-15, https://www.macstories.net/stories/macos-26-tahoe-the-macstories-review/2 (accessed 2026-12-03)
[126] All the Liquid Glass Changes in macOS Golden Gate, MacRumors, 2026-06-09, https://www.macrumors.com/2026/06/09/macos-golden-gate-liquid-glass (accessed 2026-12-03)
[127] Apple dials down Liquid Glass, and the Mac looks way better for it, The Verge, 2026-06-09, https://www.theverge.com/tech/946567/apple-macos-27-golden-gate-dev-beta-hands-on (accessed 2026-12-03)
[128] 6 Months with Liquid Glass: An Accessibility Audit, The Crit (Nikki Kipple), 2026-03-23, https://thecrit.co/resources/liquid-glass-accessibility-audit (accessed 2026-12-03)
[129] Branding, Apple, Human Interface Guidelines, 2026-09-09, https://developer.apple.com/design/human-interface-guidelines/branding (accessed 2026-12-03)
[130] Gauges, Apple, Human Interface Guidelines, 2022-09-23, https://developer.apple.com/design/human-interface-guidelines/gauges (accessed 2026-12-03)
[131] VoiceOver, Apple, Human Interface Guidelines, 2025-03-07, https://developer.apple.com/design/human-interface-guidelines/voiceover (accessed 2026-12-03)
[132] Gestures, Apple, Human Interface Guidelines, 2026-10-28, https://developer.apple.com/design/human-interface-guidelines/gestures (accessed 2026-12-03)
