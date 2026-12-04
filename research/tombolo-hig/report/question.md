# Pergunta (thought42, modo Standard, 2026-12-03, pt-BR)

Asked: "investigue mais links da doc da apple e prepare um relatorio de ux e ui design e aplique as guidelines da apple no Tombolo" (Luisa, 2026-12-03). Este estágio R cobre a pesquisa e o relatório; a aplicação é dos estágios B e D.

Real question: o que precisa mudar no mockup do Tombolo (spec visual de um app macOS nativo) para ele parecer e se comportar como um app de Mac do ciclo macOS 26 (Liquid Glass), em que ordem, com que custo, e onde a HIG bate de frente com decisões que a Luisa já tomou (F1 a F13) ou que o builder tomou (DESIGN.md v3.1).

Good answer looks like: resposta direta no topo; diagnóstico por área com ids dos achados e prints; tabela priorizada P0/P1/P2 com regra citada, esforço, mockup ou só nativo, confiança; lista de conflitos com decisão pedida à Luisa; guia de construção nativa (SwiftUI/AppKit) com links; páginas consultadas com data de mudança.

Assumptions:
- O alvo é macOS 26 (Tahoe) com Liquid Glass; não há meta de suportar macOS 15 ou anterior no visual. Se a Luisa quiser suportar versões antigas, as recomendações de material mudam (fallback para NSVisualEffectView).
  - Revisão durante a pesquisa: a HIG de 2026-12-03 e a WWDC26 já descrevem o macOS 27, que mantém o Liquid Glass e muda a sidebar (até as bordas), a opacidade (mais alta, com controle do sistema) e a borda de rolagem (hard sob título). O alvo passa a ser a HIG atual, o que inclui o macOS 27; as diferenças para o 26 ficam marcadas no relatório.
- As decisões em COMMON.md não são reabertas: moldura em aparência do sistema, temas só no conteúdo, F-items acima da HIG, HIG acima do DESIGN.md.
- HTML só emula; o que não dá para emular vira nota nativa.
- Público: desenvolvedoras KMP em MacBook, sessões longas, IDE e simulador abertos ao lado.

## Sub-perguntas
1. Dados atuais: o que a HIG (corpus de 2026-12-03) exige do macOS para janela, toolbar, sidebar, menus, materiais, ícones, apresentação, arquivos, tela cheia, Dock e busca? Evidência: corpus/md + rules.jsonl; páginas ao vivo para conferir.
2. Mecanismo: por que a Apple pede isso (princípios de design, ergonomia do Mac, muitas janelas, recursos do sistema)? Evidência: designing-for-macos, design-principles, sessões WWDC25 (transcrições).
3. Estado do Tombolo: o que o mockup atual segue e o que não segue? Evidência: findings WIN/CMD/VIS/INT, prints before, vision.
4. Implementação nativa: quais APIs SwiftUI/AppKit entregam cada item (toolbar, NavigationSplitView, inspector, commands, Dock menu, full screen, restauração, Icon Composer, SF Symbols, glassEffect)? Evidência: developer.apple.com/documentation.
5. Emulação web: como o mockup mostra materiais e preferências de acessibilidade (backdrop-filter, prefers-reduced-transparency, prefers-contrast, forced-colors, prefers-reduced-motion) e quais números de contraste e alvo valem? Evidência: MDN, W3C (Media Queries 5, WCAG 2.2), caniuse.
6. Conflitos: onde a HIG conflita com F1 a F13 e com o DESIGN.md (rail de 52 px, temas na moldura, Cmd+K, lua e globo, escala tipográfica, uma cor de ênfase, modal só para paleta)? Evidência: FEEDBACK-1, DESIGN, findings.
7. Contrário: o que críticos dizem do Liquid Glass (legibilidade, contraste, acessibilidade, desempenho) e o que isso muda para o Tombolo? Evidência: NN/g, relatos de desenvolvedores, imprensa técnica, respostas da própria Apple (Reduzir Transparência, opção Tinted no 26.1).
8. Prioridade: com base em 1 a 7, qual a ordem P0/P1/P2 e o esforço?

## Regra de suficiência
Standard: 20+ fontes citadas de 10+ domínios, 15+ abertas; cada afirmação-chave com 2 fontes (uma A) ou marcada como fonte única; últimas 5 fontes sem mudar a resposta; dissidência tratada; datas do corpus registradas.
