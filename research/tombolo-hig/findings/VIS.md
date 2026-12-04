# VIS: materiais, Liquid Glass e linguagem visual

Auditoria do protótipo Tombolo (`~/research/agent-studio/apps/macos/mockup/src`, somente leitura) contra as HIG da Apple, macOS 26. Data do corpus: 2026-12-03.

## Páginas lidas e data da última mudança (corpus/INDEX.md)

- materials: September 9, 2025
- dev-adopting-liquid-glass: n/d (documentação do desenvolvedor)
- dev-liquid-glass: n/d
- dev-applying-liquid-glass-to-custom-views: n/d
- dev-landmarks-building-an-app-with-liquid-glass: n/d
- dev-nsglasseffectview: n/d
- dev-scrolledgeeffectstyle: n/d
- color: December 16, 2025
- dark-mode: August 6, 2024
- typography: December 16, 2025
- sf-symbols: July 28, 2025
- icons: June 9, 2025
- app-icons: October 28, 2026
- branding: September 9, 2026
- images: December 16, 2025
- motion: September 9, 2025
- inclusion: sem data no INDEX
- writing: December 16, 2025
- accessibility (só a parte visual): June 9, 2025
- buttons / scroll-views / toolbars / sidebars (consultadas para scroll edge, concentricidade e capitalização): ver INDEX.md

Nota de leitura: `materials.md` e `typography.md` tiveram trechos omitidos pelo compressor da sessão; as partes de macOS e as regras do `rules.jsonl` foram lidas. Páginas `sf-symbols`, `inclusion`, `images`, `app-icons` e `accessibility` entraram pelo `rules.jsonl` e por trechos; o texto integral de `sf-symbols` não foi relido.

## 1. Camadas: funcional (vidro) e conteúdo

| Camada | Elementos do Tombolo | Material |
|---|---|---|
| Funcional (vidro regular) | toolbar `.top`, rail `.rail`, sidebar `.side`, barra de status `.status` (regular, sem sombra), popovers `.pop`, tooltips/quick-look `.qd`, paleta Cmd+K, toasts, botão Run e grupos de ícones da toolbar | `.glass` |
| Funcional (clear, raro) | controle flutuante sobre captura de tela grande | `.glass.clear` |
| Conteúdo | transcrição `.chat`, blocos de código, `.card`, listas de arquivos, cartões do inspector, campos de texto | sólido do tema, sem blur |

A Apple proíbe vidro na camada de conteúdo (materials:1). Controles da moldura recebem tinta só na ação principal (Run) e no item selecionado; ícones e texto sobre vidro ficam neutros (color:12). Raios concêntricos: barra 22, controle interno 16, e assim por diante (VIS-07). Scroll edge: VIS-05. Extensão de fundo sob a sidebar: VIS-06 (nativo).

## 2. Receita web testada (Liquid Glass regular + scroll edge)

Arquivos: `shots/VIS/glass-recipe.css` (receita), `shots/VIS/glass-recipe.html` (página de teste), `shots/VIS/steps.json` (roteiro do `ui-v3/tools/cdp.py`, somente leitura) e quatro prints: `recipe-light.png`, `recipe-dark.png`, `recipe-reduced-transparency.png`, `recipe-contrast-more.png`. Chrome 158.0.8127.88, viewport 900x520, conteúdo colorido rolado 60px por baixo da toolbar, sidebar e um botão flutuante.

```css
/* Tombolo, Liquid Glass approximation for the frame (toolbar, sidebar, floating controls).
   Frame only. Never on transcript, code, cards (HIG materials: "Don't use Liquid Glass in the content layer."). */
:root{
  /* system-appearance frame tokens (light) */
  --glass-tint: 246 247 248;          /* rgb channels of the base tint */
  --glass-a: .78;                     /* regular variant alpha */
  --glass-a-clear: .22;               /* clear variant alpha, only over rich backdrops */
  --glass-blur: 22px;
  --glass-sat: 1.8;
  --glass-edge: rgb(255 255 255 / .7);        /* specular rim, top-left lit */
  --glass-edge-dim: rgb(255 255 255 / .12);
  --glass-shadow: 0 8px 28px rgb(0 0 0 / .14), 0 1px 2px rgb(0 0 0 / .1);
  --glass-solid: rgb(236 238 240);            /* fallback opaque */
  --content-edge: rgb(255 255 255);           /* content-layer bg that the scroll edge fades into */
}
@media (prefers-color-scheme:dark){
  :root{
    --glass-tint: 38 40 44; --glass-a: .82; --glass-a-clear:.2;
    --glass-edge: rgb(255 255 255 / .22); --glass-edge-dim: rgb(255 255 255 / .04);
    --glass-shadow: 0 10px 30px rgb(0 0 0 / .45), 0 1px 2px rgb(0 0 0 / .5);
    --glass-solid: rgb(44 46 50); --content-edge: rgb(30 31 34);
  }
}
.glass{
  position:relative;
  background:rgb(var(--glass-tint) / var(--glass-a));
  -webkit-backdrop-filter:blur(var(--glass-blur)) saturate(var(--glass-sat));
  backdrop-filter:blur(var(--glass-blur)) saturate(var(--glass-sat));
  /* specular rim: bright on the lit corner, faint on the opposite one */
  box-shadow:
    inset 1px 1px 0 var(--glass-edge),
    inset -1px -1px 0 var(--glass-edge-dim),
    inset 0 0 18px rgb(255 255 255 / .06),
    var(--glass-shadow);
}
.glass.clear{background:rgb(var(--glass-tint) / var(--glass-a-clear)); --glass-blur:10px; --glass-sat:1.4}
/* no backdrop-filter: opaque surface, same shape */
@supports not ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))){
  .glass,.glass.clear{background:var(--glass-solid)}
}
/* Reduce Transparency (macOS Accessibility > Display). MDN: experimental, limited availability. */
@media (prefers-reduced-transparency:reduce){
  .glass,.glass.clear{background:var(--glass-solid);-webkit-backdrop-filter:none;backdrop-filter:none}
}
/* Increase Contrast: opaque plus a real 1px border (3:1 for control borders) */
@media (prefers-contrast:more){
  .glass,.glass.clear{background:var(--glass-solid);-webkit-backdrop-filter:none;backdrop-filter:none;
    box-shadow:inset 0 0 0 1px CanvasText}
}
@media (forced-colors:active){
  .glass,.glass.clear{background:Canvas;backdrop-filter:none;box-shadow:none;border:1px solid CanvasText}
}
/* Scroll edge effect under a floating toolbar: variable blur (soft) + fade into the content color. */
.edge-top{position:sticky;top:0;height:104px;margin-bottom:-104px;z-index:2;pointer-events:none;
  background:linear-gradient(var(--content-edge) 0%, rgb(from var(--content-edge) r g b / .85) 50%, transparent 100%);
  -webkit-backdrop-filter:blur(10px);backdrop-filter:blur(10px);
  -webkit-mask-image:linear-gradient(#000 55%, transparent);mask-image:linear-gradient(#000 55%, transparent)}
.edge-top.hard{background:linear-gradient(var(--content-edge) 0 70%, transparent);
  -webkit-mask-image:none;mask-image:none;backdrop-filter:none;border-bottom:0}
@supports not (color:rgb(from red r g b / .5)){
  .edge-top{background:linear-gradient(var(--content-edge), transparent)}
}
@media (prefers-reduced-transparency:reduce),(prefers-contrast:more){
  .edge-top{backdrop-filter:none;-webkit-backdrop-filter:none;-webkit-mask-image:none;mask-image:none;
    background:var(--content-edge);height:1px;margin-bottom:-1px;box-shadow:0 1px 0 CanvasText}
}
/* concentric radii: inner = outer - padding */
.glass.bar{--pad:6px;--R:22px;border-radius:var(--R);padding:var(--pad)}
.glass.bar .ctl{border-radius:calc(var(--R) - var(--pad))}
```

**Resultado (conferido com visão sobre os prints):** claro e escuro mostram o fundo colorido borrado e dessaturado atrás da sidebar, rim claro no canto iluminado e sombra suave; texto legível; o fade sob a toolbar leva o laranja de saturado a creme nos ~40px abaixo da barra. Reduzir transparência e Aumentar contraste (emulados por CDP; `matchMedia` retornou `true` nas duas) deixam todas as superfícies opacas, e no segundo caso com borda de 1px. `CSS.supports` de `backdrop-filter` e de cor relativa (`rgb(from ...)`) retornou `true`.

**Primeira versão e correção:** com alpha .56 (claro) e .5 (escuro) o vidro ficava mais fiel ao nativo, mas o contraste de `--ink` sobre fundo preto caía para 4,9:1 e o de texto claro sobre fundo branco no escuro para 2,6:1 (cálculo WCAG, tinta 246,247,248 e 38,40,44). Subi para .78 e .82: pior caso 9,4:1 (primário claro), 5,7:1 (secundário claro) e 7,1:1 (primário escuro). O efeito ficou mais discreto na toolbar (quase creme), mais visível na sidebar. Conclusão: na web o vidro do DESIGN.md (7:1) é bem mais opaco que o da Apple, que compensa com vibrancy.

**Limites do teste:** (1) só Chrome; Firefox e Safari não foram testados. (2) `prefers-reduced-transparency` foi emulado por CDP; em Chrome estável o suporte nativo é limitado, então o fallback precisa de uma chave própria nos Ajustes ou da leitura da mídia, mas não se deve depender dela. (3) Não reproduz a refração e o "lensing" do material real; só blur, saturação, rim e sombra. (4) Backdrop-filter exige elemento sem `opacity < 1` ou `filter` no ancestral (backdrop root, MDN).

Referências de suporte: MDN `backdrop-filter` (Baseline 2024): https://developer.mozilla.org/en-US/docs/Web/CSS/backdrop-filter; MDN `prefers-contrast` (Baseline, desde maio de 2022): https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-contrast; MDN `prefers-reduced-transparency` (experimental, disponibilidade limitada): https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-transparency; MDN `<system-color>` (CanvasText, AccentColor): https://developer.mozilla.org/en-US/docs/Web/CSS/system-color.

## 3. Cor e temas: tokens para cores semânticas do sistema

Valores de referência aproximados do macOS (a Apple pede que não se fixem hex, color:10; usar só como fallback web). Moldura segue o sistema; tokens de conteúdo ficam com os temas.

| Token do Tombolo | Papel | NSColor / SwiftUI | Claro (aprox.) | Escuro (aprox.) |
|---|---|---|---|---|
| `--chrome`, `--side` | fundo da moldura | material + `windowBackgroundColor` | vidro sobre #ECECEC | vidro sobre #323232 |
| `--div`, `--line`, `--line-2` | divisores e bordas | `separatorColor` / `gridColor` | preto 10% | branco 10% |
| `--ink`, `--on-side` | texto primário | `labelColor` | preto 85% | branco 85% |
| `--ink-2` | texto secundário | `secondaryLabelColor` | preto 50% (reforçar para 5:1) | branco 55% |
| `--ink-3` | texto terciário | `tertiaryLabelColor` | preto 25% (reprova 4,5:1; ver VIS-09) | branco 25% |
| `--ctl` | ícones e bordas de controle | `controlTextColor` / `secondaryLabelColor` | #66696A para 3:1 | #A0A4A5 |
| `--hover`, `--side-hi` | hover e seleção na moldura | `quaternaryLabelColor`, `unemphasizedSelectedContentBackgroundColor` | preto 6% / cinza 15% | branco 8% / cinza 20% |
| `--accent`, `--accent-ink`, `--accent-soft` | ação principal, seleção | `controlAccentColor`, `selectedContentBackgroundColor` | do sistema (marca como padrão multicolor) | idem |
| `--focus` | anel de foco | `keyboardFocusIndicatorColor` | acento a 50% mais 2px | idem |
| `--sel` | seleção de texto | `selectedTextBackgroundColor` | acento 30% | acento 40% |
| `--ok`, `--warn`, `--err` (+ `-ink`, `-soft`) | status | `systemGreen`, `systemOrange`, `systemRed` | variantes claras | variantes escuras |
| `--on-accent` | texto sobre acento | `alternateSelectedControlTextColor` | calcular 4,5:1 | idem |
| `--shadow-1/2` | sombra | `shadowColor` | preto 8 a 16% | preto 40 a 50% |
| `--bg`, `--surface`, `--surface-2`, `--sunken` | fundo de conteúdo | `textBackgroundColor`, `controlBackgroundColor` por tema | tema | tema |
| `--code-bg`, `--code-ink`, `--c-*`, `--diff-*`, `--gutter` | editor | tema do editor | tema | tema |
| `--bezel`, `--tip-*` | maquete do celular e dicas | fora do sistema | tema | tema |

**Cor de destaque do sistema e marca (VIS-10):** se o usuário deixa o destaque em multicolor, o app usa o teal da marca como AccentColor do catálogo de assets; se escolhe outro, o sistema aplica a cor dele em botões, seleção e ícones da sidebar e o teal continua só no ícone do app, no mascote e em elementos de conteúdo com cor fixa e significado. `branding:2` pede acento com moderação e levar a cor da marca para a camada de conteúdo, onde ela é captada pelo vidro.

**Contraste com a restrição do DESIGN.md:** 7:1 para texto principal, 5:1 secundário e 4,5:1 terciário são mais estritos que as cores de rótulo do sistema; nesses papéis o DESIGN.md vence (VIS-09).

## 4. Modo escuro e os 10 temas

A página dark-mode diz "Avoid offering an app-specific appearance setting" (dark-mode:1). A lua da toolbar e um seletor de tema que pinta a janela inteira são exatamente isso (VIS-11). Com a decisão de moldura do sistema, a moldura acompanha claro/escuro e os temas viram "Tema do editor" em Ajustes; padrão Automático. Temas só escuros em sistema claro são aceitáveis como ilha de conteúdo, como no Xcode, se passarem nos contrastes (VIS-12).

## 5. Tipografia: comparação e escala final

| Papel no Tombolo | Hoje (px) | Estilo macOS (pt) | Proposta |
|---|---|---|---|
| Metadados, chips, status, código inline | 12 (105x) | Callout 12 / 15 | 12, peso 400 |
| Corpo, listas, botões | 13 (50x) | Body 13 / 16 | 13, peso 400; ênfase 600 |
| Títulos de seção (cabeçalhos, inspector) | 13/600 | Headline 13 bold | 13, peso 600 |
| Títulos pequenos | 14 (5x) e 16 (4x) | Title 3 15 / 20 | 15, peso 600 |
| Título de painel e vazios | 18 (1x) e 20 (3x) | Title 2 17 / 22; Title 1 22 / 26 | 17 (painel) e 22 (vazios) |
| Legenda mínima | 11 (só maquete) | Footnote e Caption 10 | não usar em UI; 12 é o piso |

Famílias: `--sans: -apple-system, system-ui, BlinkMacSystemFont, "Segoe UI", "Noto Sans", sans-serif` e `--mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace` (duas famílias). Pesos 400, 500, 600; sem pesos leves. O macOS não tem Dynamic Type; 13 pt é o padrão e 10 pt o mínimo (typography.md, "Ensuring legibility"). Conflito registrado em VIS-16: o DESIGN.md fixa 12/13/14/16/18/20.

## 6. Ícones: do protótipo para SF Symbols

Nomes da tabela "Standard icons" (página icons) quando existem; senão nome oficial do SF Symbols, a confirmar no app SF Symbols (pode variar por versão). Os ícones que o protótipo desenha vêm de ui.js (`IC`) e do print.

| Ícone no protótipo (chave ou uso) | SF Symbol proposto | Fonte |
|---|---|---|
| `search`, busca de chats, paleta | `magnifyingglass` | tabela Standard icons (Search) |
| `more`, `dots` (menu) | `ellipsis` | Standard icons (More) |
| `copy` | `document.on.document` | Standard icons (Copy) |
| `edit` | `pencil` (Rename) ou `square.and.pencil` (Compose / Nova conversa) | Standard icons |
| `pin` | `pin` | SF Symbols |
| `archive` | `archivebox` | Standard icons (Archive) |
| `trash` | `trash` | Standard icons (Delete) |
| Nova conversa (`plus`) | `plus` ou `square.and.pencil` | Standard icons (Add, Compose) |
| Revert all | `arrow.uturn.backward` | Standard icons (Undo) |
| Fechar, descartar | `xmark` | Standard icons (Cancel) |
| Concluído, check | `checkmark` | Standard icons (Done) |
| Pasta, projeto | `folder` | Standard icons (Folder) |
| Enviar (`send2`) | `paperplane` (a Apple usa `arrow.up.circle.fill` em chats; `square.and.arrow.up` é Compartilhar, não Enviar) | SF Symbols |
| Executar (Run) | `play.fill` | SF Symbols |
| Inspector (`insp`, `side`) | `sidebar.trailing` e `sidebar.leading` | SF Symbols |
| Terminal (`term`) | `terminal` | SF Symbols |
| Comandos (`cmd`) | `command` | SF Symbols |
| Ramo git | `arrow.triangle.branch` | SF Symbols |
| Idioma | `globe` | SF Symbols |
| Ajustes | `gearshape` | SF Symbols |
| Bot / agente (`bot`) | custom (mascote); alternativa `cpu` ou `sparkles` | SF Symbols |
| `plug`, `server` | `powerplug`, `server.rack` | SF Symbols |
| `mail` | `envelope` | SF Symbols |
| `zap` | `bolt` | SF Symbols |
| `hash` | `number` | SF Symbols |
| Revisar mudanças (olho) | `eye` | SF Symbols |
| Contexto/atualizar (rodadas) | `arrow.clockwise` | SF Symbols |
| Gasto hoje | `dollarsign.circle` | SF Symbols |
| Dispositivo/celular | `iphone` | SF Symbols |
| Tema (`moon`) | remover (VIS-11) | dark-mode:1 |
| Estados `idle/thinking/working/waiting/blocked/done` | `circle`, `ellipsis.circle`, `gearshape.2`, `hourglass`, `exclamationmark.triangle`, `checkmark.circle` | SF Symbols |

Não confirmei cada nome contra o app SF Symbols (sem acesso); os da coluna "Standard icons" vêm da página icons do corpus. Custom symbols (mascote): sf-symbols:27 e :28 pedem sem variantes embutidas e com texto alternativo.

## 7. Ícone do app e marca

VIS-25 e VIS-26. App icon no macOS 26: Icon Composer, 2 a 4 camadas vetoriais sem máscara, variantes padrão, escuro, tinted e clear, mesma silhueta; a página app-icons teve mudança em October 28, 2026 sobre formatos de ícone. Branding: logo não deve se repetir pela interface (branding:7), a marca cede ao conteúdo (branding:5), acento com moderação (branding:2).

## 8. Movimento e escrita

Motion: VIS-27 (reduzir movimento mantém fades) e VIS-28 (sem animação em ações frequentes). Escrita: VIS-31 (capitalização) e VIS-32 (tom). Para pt-BR, a regra de capitalização da Apple em português não está no corpus.

## Achados

### VIS-01 A moldura é plana e opaca; falta o material Liquid Glass

- **Regra:** "Use Liquid Glass effects sparingly." (https://developer.apple.com/design/human-interface-guidelines/materials#Liquid-Glass; id `materials:2`)
- **Situação:** Falta
- **Evidência:** src/styles.css:41 `.top` , :66 `.rail`, :75 `.side`, :512 `.status` usam fundo sólido (`var(--chrome)`, `var(--side)`) e `border` de 1px; grep por `backdrop-filter` em styles.css retorna 0 ocorrências; print `shots/before/en-studio-light-1440.png` mostra toolbar, rail, sidebar e status como faixas chapadas.
- **Mudança proposta:** Criar a classe `.glass` (receita testada na seção 2 do VIS.md) e aplicar em `.top`, `.rail`, `.side`, popovers `.pop`, paleta de comandos e botões flutuantes; sem borda de 1px (a borda vira o rim especular). Nativo: toolbar, sidebar e inspector padrão de `NSSplitViewController`/`NavigationSplitView`, que adotam o vidro sozinhos; custom só com `NSGlassEffectView` (sem fundo próprio nos controles). Usar o vidro com moderação: toolbar, sidebar, rail, flutuantes. A barra de status pode ficar em material regular sem sombra.
- **Prioridade:** P0
- **Esforço:** M
- **Conflito com DESIGN.md:** Nenhum. A decisão de moldura do sistema já prevê o material; o DESIGN.md pede contraste 7:1 e a receita mantém isso com alpha .78 (ver VIS-03).

### VIS-02 Camada de conteúdo deve continuar sem vidro

- **Regra:** "Don’t use Liquid Glass in the content layer." (https://developer.apple.com/design/human-interface-guidelines/materials#Liquid-Glass; id `materials:1`)
- **Situação:** OK
- **Evidência:** src/styles.css:143 `.card`, `.chat` transcrição, `.code` e `.shot` usam `var(--surface)`/`var(--code-bg)` sólidos com `border` e sombra leve; nenhum desses recebe blur.
- **Mudança proposta:** Manter. Regra de código: `.glass` só em `.top`, `.rail`, `.side`, `.pop`, `.qd`, `.toast`, `.fab`; nunca em `.card`, `.chat .msg`, `.code`, `.tfiles`. Incluir isso como comentário no topo de styles.css e checagem em tools/ (grep de `.glass` dentro de seletores de conteúdo).
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-03 Texto sobre o vidro precisa de contraste no pior fundo (vibrancy não existe na web)

- **Regra:** "Help ensure legibility by using vibrant colors on top of materials." (https://developer.apple.com/design/human-interface-guidelines/materials#Standard-materials; id `materials:5`)
- **Situação:** Parcial
- **Evidência:** Medi com `ink #0F1F21` sobre vidro claro (tinta 246,247,248): alpha .56 dá 4,9:1 sobre preto e 7,3:1 sobre vermelho puro; no escuro (tinta 38,40,44, texto #E8EFF0) alpha .5 dá 2,6:1 sobre branco. Com alpha .78 (claro) e .82 (escuro) o pior caso sobe para 9,4:1 e 7,1:1; texto secundário #344347 fica em 5,7:1 (>= 5:1 do DESIGN.md). Cálculo reproduzível no VIS.md, seção 2.
- **Mudança proposta:** Fixar `--glass-a: .78` (claro) e `.82` (escuro) na receita; manter tokens opacos de texto (`--ink`, `--ink-2`) sobre o vidro em vez de cores com transparência. Nativo: usar `NSColor.labelColor` e variantes, que já aplicam vibrancy (`materials:7`). Rodar tools/contrast.py com fundos de pior caso (preto, branco, saturados) para cada tema de conteúdo.
- **Prioridade:** P1
- **Esforço:** P
- **Conflito com DESIGN.md:** Parcial: a Apple aceita menos opacidade porque faz vibrancy; na web o 7:1 do DESIGN.md manda, então o vidro fica mais opaco que o nativo.

### VIS-04 Variante clear só sobre fundos ricos; o Tombolo quase não tem fundos ricos

- **Regra:** "Only use clear Liquid Glass for components that appear over visually rich backgrounds." (https://developer.apple.com/design/human-interface-guidelines/materials#Liquid-Glass; id `materials:3`)
- **Situação:** Não se aplica
- **Evidência:** A tela principal é texto, código e cards; o único fundo rico é a captura de tela do app em teste (`.shot`, :199) dentro da transcrição.
- **Mudança proposta:** Usar só a variante regular. Reservar `.glass.clear` (alpha .22, blur 10px) para um botão flutuante sobre a captura de tela ou imagem grande, com camada de escurecimento dimmer se o texto ficar abaixo de 4,5:1. Não oferecer opção clear/tinted global no Ajustes.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-05 Sem scroll edge effect sob a toolbar

- **Regra:** "Optimize for legibility when content scrolls beneath controls." (https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass#Controls; id `dev-adopting-liquid-glass:12`)
- **Situação:** Falta
- **Evidência:** Print `en-studio-light-1440.png`: o conteúdo (maquete do celular) é cortado em linha dura no pé do cabeçalho `.conv-h`; src/styles.css não tem máscara nem gradiente nesse ponto.
- **Mudança proposta:** Adicionar `.edge-top` sticky no topo do scroll da transcrição (receita testada: gradiente da cor do conteúdo + blur 10px com `mask-image`; estilo hard para toolbar com muitos controles, soft para o resto), uma por painel e com a mesma altura. Nativo: padrão automático do scroll view; `scrollEdgeEffectStyle(.hard, for: .top)` só se a barra de texto fora do vidro precisar. Sem efeito quando não há conteúdo passando sob a barra.
- **Prioridade:** P1
- **Esforço:** M
- **Conflito com DESIGN.md:** nenhum

### VIS-06 Fundo estendido sob a sidebar e o inspector

- **Regra:** "Extend content beneath sidebars and inspectors." (https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass#Navigation; id `dev-adopting-liquid-glass:19`)
- **Situação:** Só nativo
- **Evidência:** src/styles.css:75 `.side` e :`#app` grid colocam sidebar e main lado a lado sem sobreposição; não há conteúdo passando sob a sidebar.
- **Mudança proposta:** Nativo: `backgroundExtensionEffect()` no conteúdo ao lado da sidebar e `NavigationSplitView`/`NSSplitViewController` com safe areas corretas. No protótipo basta posicionar a sidebar `.glass` com `position:sticky` sobre a coluna da transcrição, apenas se o produto optar por sidebar flutuante; senão manter coluna e só trocar o material. Não vale o custo na web.
- **Prioridade:** P2
- **Esforço:** M
- **Conflito com DESIGN.md:** nenhum

### VIS-07 Raios de canto não são concêntricos

- **Regra:** "Consider aligning the shape of controls with other rounded elements throughout the interface." (https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass#Controls; id `dev-adopting-liquid-glass:13`)
- **Situação:** Parcial
- **Evidência:** src/styles.css: `border-radius` usa 4px (14x), 6px (`--r`, 40x), 8px (13x), 10px (`--r2`, 15x), 12px (7x), 999px (10x) e valores soltos; controles de 32px têm raio 6px dentro de barras sem raio.
- **Mudança proposta:** Definir `--R-bar` e derivar: raio interno = raio externo menos padding (`calc(var(--R) - var(--pad))`, como em `.glass.bar .ctl` da receita). Escala proposta: 4 (chips), 8 (controles de 32px), 12 (cards), 16/22 (barras e painéis flutuantes), cápsula para controles em barra de vidro. Nativo: `.concentric` / `ConcentricRectangle` e `NSGlassEffectView.cornerRadius`.
- **Prioridade:** P2
- **Esforço:** M
- **Conflito com DESIGN.md:** Raios hoje seguem múltiplos de 2, não de 4; o DESIGN.md só fixa múltiplos de 4 para espaçamento, sem conflito.

### VIS-08 Cor de destaque deve ficar na ação principal e fora do vidro

- **Regra:** "Apply color sparingly to the Liquid Glass material, and to symbols or text on the material." (https://developer.apple.com/design/human-interface-guidelines/color#Liquid-Glass-color; id `color:12`)
- **Situação:** Parcial
- **Evidência:** Print `en-studio-light-1440.png`: Run (teal) é a ação principal, mas rail ativo, seletor de chat, medidor de contexto e botão de inspector ativo também usam tons de `--accent`; src/styles.css:58 `.ib[aria-pressed=true]` pinta fundo `--accent-soft`; :69 rail ativo usa `--side`.
- **Mudança proposta:** Pintar de acento só o botão Run (fundo, não o ícone) e o item selecionado da sidebar; rail ativo e botão de inspector ficam com `--hover` neutro e ícone em `labelColor`. Status mantém cor mais ícone e texto.
- **Prioridade:** P1
- **Esforço:** P
- **Conflito com DESIGN.md:** Alinha com "uma ênfase de cor por tela" do DESIGN.md; não há conflito.

### VIS-09 Tokens de cor não mapeiam para cores semânticas do sistema

- **Regra:** "Avoid hard-coding system color values in your app." (https://developer.apple.com/design/human-interface-guidelines/color#System-colors; id `color:10`)
- **Situação:** Falta
- **Evidência:** themes.css define 45+ tokens fixos por tema (`--chrome`, `--div`, `--ink`, `--ctl`, `--accent`...), e nada reage a `prefers-color-scheme` (grep em styles.css: 0 ocorrências).
- **Mudança proposta:** Separar dois conjuntos: tokens de moldura que seguem o sistema (tabela da seção 3 do VIS.md, claro e escuro, com `color-scheme: light dark` e `light-dark()`), e tokens de conteúdo que os 10 temas pintam (`--bg`, `--surface`, `--code-*`, `--c-*`, `--diff-*`). Nativo: `NSColor.labelColor`, `separatorColor`, `controlAccentColor`, `windowBackgroundColor`; nunca hex fixo para esses papéis.
- **Prioridade:** P0
- **Esforço:** G
- **Conflito com DESIGN.md:** Conflito: a Apple tertiaryLabel (25% de opacidade) tem cerca de 1,9:1 sobre #ECECEC, abaixo dos 4,5:1 terciário do DESIGN.md. Recomendo o DESIGN.md: mapear `--ink-3` para secondaryLabel reforçado ou cor opaca com 4,5:1, e usar tertiaryLabel só para placeholder e desabilitado.

### VIS-10 Cor de destaque do sistema e cor da marca precisam conviver

- **Regra:** "Avoid redefining the semantic meanings of dynamic system colors." (https://developer.apple.com/design/human-interface-guidelines/color#System-colors; id `color:11`)
- **Situação:** Falta
- **Evidência:** Há um único `--accent` teal por tema (`themes.css`); não existe leitura de `AccentColor` nem de seleção multicolor.
- **Mudança proposta:** Regra: se o destaque do sistema for multicolor, usar o teal da marca como `controlAccentColor` do app (Assets: AccentColor); se a pessoa escolher outro, o sistema troca botões, seleção e ícones da sidebar e a marca fica só no ícone do app, no mascote e em elementos fixos (a Apple mantém cor fixa só em ícones de sidebar com significado). No protótipo, simular com `--accent: AccentColor` e fallback `#0B606A`; calcular o texto sobre o acento com `--on-accent` automático (preto ou branco com 4,5:1), porque amarelo e verde do sistema reprovam com branco.
- **Prioridade:** P1
- **Esforço:** M
- **Conflito com DESIGN.md:** Conflito parcial: o DESIGN.md fixa contraste de ícones 3:1 e de texto 5:1; alguns acentos do sistema não alcançam. Recomendo o DESIGN.md: aplicar `--on-accent` calculado e, se ainda faltar, usar fundo neutro com ícone colorido.

### VIS-11 Botão de lua na toolbar e seletor de tema pintando a janela viram ajuste de aparência próprio

- **Regra:** "Avoid offering an app-specific appearance setting." (https://developer.apple.com/design/human-interface-guidelines/dark-mode#Best-practices; id `dark-mode:1`)
- **Situação:** Falta
- **Evidência:** ui.js:22 ícone `moon`; views.js `mi("theme","moon")` abre o seletor de 10 temas; `DEF.theme = "studio-light"` (core.js) ignora `prefers-color-scheme` exceto na migração de v3.
- **Mudança proposta:** Remover a lua da toolbar. Mover os temas para Ajustes > Aparência > Tema do editor (afeta só transcrição, código e cards). Padrão "Automático": segue a aparência do sistema e, se o tema escolhido tiver par (GitHub claro e escuro, Studio claro e escuro, Solarized), troca sozinho. Manter o visual antigo atrás de uma chave "Tema pinta a janela toda" (decisão já tomada). Nativo: sem NSAppearance forçada.
- **Prioridade:** P0
- **Esforço:** M
- **Conflito com DESIGN.md:** Nenhum com o DESIGN.md; o brief já decidiu mover os temas para o conteúdo.

### VIS-12 Dez temas só no conteúdo: quando o tema escuro encontra o sistema claro

- **Regra:** "Test your content to make sure that it remains comfortably legible in both appearance modes." (https://developer.apple.com/design/human-interface-guidelines/dark-mode#Best-practices; id `dark-mode:3`)
- **Situação:** Parcial
- **Evidência:** Os temas estão definidos em themes.css em blocos `[data-theme=id]`; `studio-dark`, `dracula`, `nord` etc. pintam também `--chrome` e `--side` (print `en-nord-1440.png`: toda a janela escura, moldura incluída).
- **Mudança proposta:** Com moldura do sistema, os temas escuros em sistema claro mostram uma ilha escura no centro, como os temas do Xcode; aceitável se o tema pintar também o gutter e o fundo do scroll inteiro e tiver 7:1. Testar cada tema em 4 combinações (sistema claro/escuro, Aumentar Contraste ligado/desligado). Hoje só os temas studio têm par claro e escuro; github tem par; os outros 6 (dracula, nord, one-dark, solarized-dark, tokyo-night, catppuccin-mocha) são só escuros.
- **Prioridade:** P1
- **Esforço:** M
- **Conflito com DESIGN.md:** nenhum

### VIS-13 Sem suporte a Reduzir Transparência, Aumentar Contraste e forced-colors

- **Regra:** "Make sure all your app’s colors work well in light, dark, and increased contrast contexts." (https://developer.apple.com/design/human-interface-guidelines/color#Best-practices; id `color:2`)
- **Situação:** Falta
- **Evidência:** grep em src/styles.css: `prefers-contrast`, `prefers-reduced-transparency`, `forced-colors` e `prefers-color-scheme` não aparecem; só `prefers-reduced-motion` (:905).
- **Mudança proposta:** Adotar os fallbacks da receita: `@media (prefers-reduced-transparency:reduce)` e `(prefers-contrast:more)` trocam o vidro por superfície opaca com borda de 1px em `CanvasText`; `@supports not (backdrop-filter...)` usa o mesmo sólido; `forced-colors:active` usa `Canvas`/`CanvasText`. Suporte: `prefers-contrast` é Baseline desde 2022 (https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-contrast); `backdrop-filter` é Baseline 2024 (https://developer.mozilla.org/en-US/docs/Web/CSS/backdrop-filter); `prefers-reduced-transparency` é experimental e de disponibilidade limitada (https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-transparency). Testado no Chrome 158: as três consultas casaram com emulação CDP e o vidro virou opaco (prints em shots/VIS/).
- **Prioridade:** P1
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-14 Branco puro e cores fixas no tema studio-light e na moldura

- **Regra:** "Soften the color of white backgrounds." (https://developer.apple.com/design/human-interface-guidelines/dark-mode#Dark-Mode-colors; id `dark-mode:7`)
- **Situação:** Parcial
- **Evidência:** themes.css studio-light: `--bg:#FFFFFF`, `--surface:#FFFFFF`, `--on-accent:#FFFFFF`, `--tip-ink:#FFFFFF`; styles.css:44 semáforos `#FF5F57`, `#FEBC2E`, `#28C840`; :395 `#e6e6e6` e `#6a6a6a` na maquete do celular.
- **Mudança proposta:** Trocar `#FFFFFF` do fundo de conteúdo por um branco suave (ex.: `#FBFCFC`) e `--on-accent` por tom que ainda passe 4,5:1; semáforos são desenhados pelo sistema no app nativo (ver VIS-24); a maquete do celular é imagem de um app de terceiro e pode manter cores próprias.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** O próprio DESIGN.md proíbe branco puro; studio-light o usa. Corrigir o código, não a regra.

### VIS-15 Pilha de fontes: SF Pro via sistema está certa; faltam system-ui e a ordem

- **Regra:** "Minimize the number of typefaces you use, even in a highly customized interface." (https://developer.apple.com/design/human-interface-guidelines/typography#Conveying-hierarchy; id `typography:5`)
- **Situação:** Parcial
- **Evidência:** src/styles.css:8 `--sans:-apple-system,BlinkMacSystemFont,"SF Pro Text","Segoe UI",...`; :9 `--mono:ui-monospace,"SF Mono",...`; body 13px/1.45.
- **Mudança proposta:** Usar `--sans: -apple-system, system-ui, BlinkMacSystemFont, "Segoe UI", "Noto Sans", sans-serif` (sem nomear "SF Pro Text": no macOS o `-apple-system` já escolhe Text ou Display pelo tamanho) e `--mono: ui-monospace, "SF Mono", Menlo, Consolas, monospace`. Duas famílias no total, como a Apple pede. Nativo: `NSFont.systemFont`, `monospacedSystemFont`.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-16 Escala tipográfica diverge dos estilos de texto do macOS

- **Regra:** "Consider using the built-in text styles." (https://developer.apple.com/design/human-interface-guidelines/typography#Using-system-fonts; id `typography:9`)
- **Situação:** Parcial
- **Evidência:** src/styles.css: font-size 12px (105x), 13px (50x), 14px (5x), 16px (4x), 20px (3x), 18px (1x), 11px (1x, só em `.dev .nav`, maquete do celular). macOS (typography.md): Body 13, Callout 12, Subheadline 11, Footnote 10, Title 3 15, Title 2 17, Title 1 22, Large Title 26.
- **Mudança proposta:** Escala final proposta: 12 (Callout, metadados), 13 (Body e Headline em 600), 15 (Title 3), 17 (Title 2), 22 (Title 1). Substituir 14 e 16 por 13 ou 15, 18 por 17, 20 por 22; são só 13 ocorrências. Entrelinha 16/15/20/22/26 pt como na tabela da Apple (hoje 1.45 fixo). Mínimo 10 pt (typography:1); o menor tamanho de UI real é 12px, acima dele.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** Conflito: o DESIGN.md fixa 12/13/14/16/18/20. Recomendo seguir a Apple, porque 13 e 12 já coincidem e o desvio afeta poucas linhas; atualizar o DESIGN.md.

### VIS-17 Pesos 550 e 800 fora da escala 400/500/600

- **Regra:** "In general, avoid light font weights." (https://developer.apple.com/design/human-interface-guidelines/typography#Ensuring-legibility; id `typography:3`)
- **Situação:** Parcial
- **Evidência:** src/styles.css: `font-weight` 600 (64x), 550 (7x: `.proj b`:50, `.chat .tt`:85, `.newchat`, `.tabs button`, `.seg button`, `.lang`), 500 (4x), 400 (3x), 800 (2x: :379 `.dev .hdr b`, :400 `.appi`, ambos na maquete do celular). Nenhum peso leve (bom: typography:3).
- **Mudança proposta:** Trocar 550 por 500 em rótulos e 600 em títulos (SF Pro tem pesos discretos; 550 só renderiza em fonte variável). 800 da maquete do celular pode ficar. Cabeçalho (Headline) em 600; ênfase em 600; nada abaixo de 400.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-18 Dynamic Type não existe no macOS; tamanhos em px

- **Regra:** "Support larger text sizes." (https://developer.apple.com/design/human-interface-guidelines/accessibility#Vision; id `accessibility:4`)
- **Situação:** Só nativo
- **Evidência:** O protótipo usa px em todo lugar; typography.md diz que o macOS não suporta Dynamic Type e usa 13 pt como padrão.
- **Mudança proposta:** Nativo: texto com estilos do sistema (`.body`, `.callout`) e controles padrão. Web: usar `rem` com html a 13px permite zoom; preferir ajuste de zoom do app (Cmd+ e Cmd-) em Ajustes > Aparência > Tamanho do texto da transcrição (12/13/15), fora da moldura.
- **Prioridade:** P2
- **Esforço:** M
- **Conflito com DESIGN.md:** nenhum

### VIS-19 Ícones: mapear cada ícone para o SF Symbol padrão

- **Regra:** "Find icons to represent common actions." (https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass#Menus-and-toolbars; id `dev-adopting-liquid-glass:24`)
- **Situação:** Parcial
- **Evidência:** Ícones abertos inline em ui.js (`IC`) e views.js; nomes de arquivos de ícone seguem rótulos próprios (`moon`, `send2`, `term`, `dots`, `insp`, `side`, `cmd`).
- **Mudança proposta:** Tabela de mapeamento na seção 4 do VIS.md (nomes da tabela Standard icons da página icons e SF Symbols oficiais). No protótipo, renomear as chaves de `IC` para o nome do SF Symbol (ex.: `magnifyingglass`) para que o app nativo use o mesmo identificador; manter os SVG abertos por causa da licença.
- **Prioridade:** P1
- **Esforço:** M
- **Conflito com DESIGN.md:** nenhum

### VIS-20 Peso do ícone deve acompanhar o peso do texto vizinho

- **Regra:** "In general, match the weights of interface icons and adjacent text." (https://developer.apple.com/design/human-interface-guidelines/icons#Best-practices; id `icons:3`)
- **Situação:** Parcial
- **Evidência:** src/styles.css `svg.i` 16px com `stroke-width:1.6` em toda parte, ao lado de texto 12px/13px peso 400 a 600; toolbar em mobile sobe para 20px (:915).
- **Mudança proposta:** Definir `--icon-w` por contexto: 1.4 ao lado de texto 12 e 400; 1.6 ao lado de 13 e 500; 1.8 ao lado de 600. Tamanhos 14/16/20px conforme escala de SF Symbols (small/medium/large). Nativo: `.symbolRenderingMode(.monochrome)` e `Font.Weight` herdado do texto; `imageScale(.medium)`.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-21 Símbolos da toolbar sem borda ou caixa própria

- **Regra:** "Review updates to control appearance and dimensions." (https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass#Controls; id `dev-adopting-liquid-glass:9`)
- **Situação:** Parcial
- **Evidência:** src/styles.css:56 `.ib` é 32x32 com raio 6px e cor `--ink-2`; ativo ganha fundo de acento (:58); `.cmdk` (:556) tem borda de 1px `var(--ctl)`; na toolbar do print, ícones de tema, idioma e inspector têm caixa própria quando ativos.
- **Mudança proposta:** Em barras de vidro, ícones ficam sem caixa, com fundo só em hover/pressed (cápsula do sistema) e, para a ação principal, fundo de acento. Agrupar ações relacionadas numa cápsula única de vidro (`NSToolbarItemGroup`) e separar o grupo de ações do grupo de navegação. Sem texto e ícone ao mesmo tempo no mesmo botão da toolbar.
- **Prioridade:** P1
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-22 Rótulos de acessibilidade em todos os ícones, nos quatro idiomas

- **Regra:** "Provide an accessibility label for every icon." (https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass#Menus-and-toolbars; id `dev-adopting-liquid-glass:25`)
- **Situação:** Parcial
- **Evidência:** aria-label aparece em js/views.js (24), areas.js (14), chat.js (10), ui.js (10), cards.js (5), via `t("...")`; botões de ícone puro (moon, globe, inspector) têm rótulo traduzido (`theme`, `language`, `inspector` em i18n/en e pt-BR).
- **Mudança proposta:** Garantir com um teste: todo `button` sem texto visível tem `aria-label` e a chave existe nos 4 idiomas (en, pt-BR, es, zh-CN). Com a troca de ícones por SF Symbols, manter o rótulo na tradução, não no nome do símbolo. Nativo: `accessibilityLabel` em cada `NSToolbarItem`.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-23 Status com ícone e texto, não só cor

- **Regra:** "Avoid relying solely on color to differentiate between objects, indicate interactivity, or communicate essential information." (https://developer.apple.com/design/human-interface-guidelines/color#Inclusive-color; id `color:7`)
- **Situação:** OK
- **Evidência:** ui.js `stateChip` e `IC` idle/thinking/working/waiting/blocked/done; prints mostram "Done", "Needs your input", "Waiting for approval", "Stopped" com ícone, texto e cor.
- **Mudança proposta:** Manter. Ao migrar para SF Symbols, usar formas distintas por estado (`checkmark.circle`, `exclamationmark.triangle`, `hourglass`, `stop.circle`, `ellipsis.circle`) e não depender do matiz.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-24 Semáforos desenhados em HTML com cores fixas

- **Regra:** "Avoid hard-coding system color values in your app." (https://developer.apple.com/design/human-interface-guidelines/color#System-colors; id `color:10`)
- **Situação:** Só nativo
- **Evidência:** src/styles.css:44 `.lights i` com `#FF5F57`, `#FEBC2E`, `#28C840`, `aria-hidden`; no app real o sistema desenha e escurece os botões quando a janela perde o foco.
- **Mudança proposta:** No app nativo: `NSWindow` padrão com `titlebarAppearsTransparent` e toolbar unificada; não desenhar semáforos. No protótipo, manter como moldura e adicionar `:not(:focus-within)` para cinza quando a janela estiver inativa (`window blur`) para quem for usar o protótipo em demonstração.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-25 Ícone do app: camadas, máscara do sistema e variantes no macOS 26

- **Regra:** "Provide your icon in the Icon Composer format for more flexibility and control." (https://developer.apple.com/design/human-interface-guidelines/app-icons#Icon-formats; id `app-icons:5`)
- **Situação:** Falta
- **Evidência:** src/brand/logo.svg é um tile único 64x64 com cantos arredondados e o mascote i Esquadro achatado; src/brand/mascot.svg e lockup-dark.svg; modo escuro limpa o tile via `--logo-tile` (styles.css, fim do arquivo).
- **Mudança proposta:** Entregar um arquivo Icon Composer (.icon) com 2 a 4 camadas vetoriais (fundo; corpo do mascote; olhos e detalhes), sem máscara arredondada nem sombra própria (o sistema aplica máscara, highlights e blur), conteúdo primário centralizado, bordas definidas, opacidade variada para profundidade. Variantes: padrão (claro), escuro (base no claro), tinted e clear geradas e revisadas no Icon Composer; mesma silhueta em todas. Sem texto no ícone. Sem mexer na marca; só montar as camadas a partir do mascote existente. App Store e Dock exigem 1024x1024.
- **Prioridade:** P1
- **Esforço:** M
- **Conflito com DESIGN.md:** O logo tile atual carrega a máscara e a sombra no SVG; para o app nativo isso vira camadas puras, sem conflito com a marca.

### VIS-26 Logo e nome dentro da janela

- **Regra:** "Resist the temptation to display your logo throughout your app or game unless it’s essential for providing context." (https://developer.apple.com/design/human-interface-guidelines/branding#Best-practices; id `branding:7`)
- **Situação:** Parcial
- **Evidência:** src/styles.css `.brand` na toolbar (logo mais nome "Tombolo" 13px/600) sempre visível; some só o nome em 720 a 1279px (:927); mascote repetido em estado vazio (`mascotSlot`).
- **Mudança proposta:** No app nativo o nome do app fica no menu e no título da janela; a toolbar mostra o projeto ativo. Logo em Sobre, onboarding e estado vazio; fora da toolbar. No protótipo, tirar `.brand span` e deixar só o título do chat/projeto; o espaço vai para controles.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** O brief proíbe mexer na marca; aqui só muda o lugar, não o logo nem o nome.

### VIS-27 Movimento reduzido: troca animação por fade, não por corte

- **Regra:** "Be cautious with fast-moving and blinking animations." (https://developer.apple.com/design/human-interface-guidelines/accessibility#Cognitive; id `accessibility:32`)
- **Situação:** Parcial
- **Evidência:** src/styles.css:905 `@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}`; ui.js `reduced()` consulta a mesma mídia; só 8 `transition` no arquivo (.12s a .15s) e animações curtas.
- **Mudança proposta:** Manter e trocar `transition:none` por `transition: opacity .12s` nos pop-overs e no scroll edge (a Apple recomenda substituir deslocamentos por fades). Nenhuma animação em ações frequentes (motion:5): hover e foco sem translação. Permitir cancelar animações longas (replay de demonstração a 4x, `.caret`).
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-28 Sombras e elevação só no vidro e em popovers

- **Regra:** "Avoid overusing Liquid Glass effects." (https://developer.apple.com/documentation/TechnologyOverviews/adopting-liquid-glass#Visual-refresh; id `dev-adopting-liquid-glass:4`)
- **Situação:** Parcial
- **Evidência:** src/styles.css: 27 `box-shadow`, `var(--shadow-1/2)` em `.card`:143, `.pop`:310, `.qd`:428, `.toast`:515, `.frame`:356.
- **Mudança proposta:** Cards do conteúdo ficam sem sombra (borda de 1px basta; no escuro usar fundo mais claro). Sombra grande só em elementos flutuantes de vidro. Nada de glow ou camadas de vidro sobre vidro: um popover sobre toolbar usa material opaco ou `.glass` com `--glass-a` maior.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-29 Desktop tinting e transparência em componentes personalizados

- **Regra:** "Include some transparency in custom component backgrounds when appropriate." (https://developer.apple.com/design/human-interface-guidelines/dark-mode#macOS; id `dark-mode:14`)
- **Situação:** Só nativo
- **Evidência:** Sem equivalente na web; o protótipo usa fundos sólidos por tema.
- **Mudança proposta:** Nativo: com graphite como destaque, a janela puxa cor da área de trabalho; componentes custom com fundo visível em estado neutro devem ter algum alpha (`NSVisualEffectView` ou `NSColor.withAlphaComponent`). Não usar alpha em componentes que usam cor de estado.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-30 Imagens: sRGB/P3 e @2x das capturas de tela de demonstração

- **Regra:** "Include a color profile with each image." (https://developer.apple.com/design/human-interface-guidelines/images#Best-practices; id `images:3`)
- **Situação:** Parcial
- **Evidência:** src/styles.css:199 `.shot` usa captura desenhada (SVG/HTML), não bitmap; `shots/before/*.png` são geradas pelo Chrome em sRGB.
- **Mudança proposta:** Se o app tiver bitmaps (capturas de tela do dispositivo emulado), incluir perfil sRGB ou Display P3 e entregar @2x; preferir SVG para ilustrações. Escurecer levemente imagens de fundo branco em tema escuro (dark-mode:7).
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum

### VIS-31 Capitalização de botões e itens de menu em inglês

- **Regra:** "Adopt capitalization rules that align with your app’s style, then apply them consistently." (https://developer.apple.com/design/human-interface-guidelines/writing#Best-practices; id `writing:8`)
- **Situação:** Parcial
- **Evidência:** i18n/en.json: "New chat", "Revert all", "Keep source files", "Search chats", "Show or hide the inspector", "Open Settings" (misturado: "Grant Screen Recording" em title-style). A página buttons diz: "To be consistent with platform experiences, use title-style capitalization".
- **Mudança proposta:** Em en (macOS): botões, itens de menu, títulos de janela e abas em title-style ("New Chat", "Revert All", "Keep Source Files", "Search Chats"); descrições, dicas e mensagens em sentence-style. Em pt-BR manter só a primeira palavra em maiúscula ("Nova conversa", "Reverter tudo"), que é a convenção do macOS em português (não consta no corpus; confirmar no Apple Style Guide). Escolher uma regra por tipo de elemento e aplicar com teste em i18n.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** O DESIGN.md não fixa capitalização; sem conflito.

### VIS-32 Tom, verbos nos botões e mensagens de erro

- **Regra:** "Build language patterns." (https://developer.apple.com/design/human-interface-guidelines/writing#Best-practices; id `writing:7`)
- **Situação:** OK
- **Evidência:** en/pt-BR usam verbos nos botões (Send/Enviar, Run/Rodar, Revert all/Reverter tudo), "Settings/Ajustes" como no macOS, vazios com próxima ação (`emptyBody`), sem "Oops" nem "We" (grep em i18n/en.json: 0 ocorrências).
- **Mudança proposta:** Manter. Dois ajustes: padronizar "Rodar" versus "Executar" (Xcode pt-BR usa Executar; verificar) e evitar "clicar" em textos que valem também para teclado (`kSend`). Frases de erro sem culpar a pessoa e com a correção ao lado do campo.
- **Prioridade:** P2
- **Esforço:** P
- **Conflito com DESIGN.md:** nenhum
