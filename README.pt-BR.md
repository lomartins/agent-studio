<p align="center"><a href="README.md">English</a> | <b>Português (Brasil)</b></p>

<p align="center">
  <a href="https://lomartins.github.io/agent-studio/mockup.html"><img src="apps/macos/mockup/src/brand/logo.svg" alt="Logo do Tombolo: um robô branco de olhos pretos sobre um quadrado escuro" width="128"></a>
</p>

<h1 align="center">agent-studio</h1>

<p align="center">
  <b>Sete pesquisadores de IA. Um quadro-negro. Um veredito.</b><br>
  O estudo aberto por trás do <b>Tombolo</b>, um estúdio de código com IA nativo para macOS,<br>
  feito para Kotlin Multiplatform, e o harness multiagente que o escreveu.
</p>

<p align="center">
  <a href="https://lomartins.github.io/agent-studio/mockup.html"><img src="https://img.shields.io/badge/prot%C3%B3tipo-no%20ar-C6F135?labelColor=101217" alt="Protótipo no ar"></a>
  <a href="https://lomartins.github.io/agent-studio/report-v2.html"><img src="https://img.shields.io/badge/relat%C3%B3rio-v2%2C%20auditado-F5F4EE?labelColor=101217" alt="Relatório v2, auditado"></a>
  <a href="https://lomartins.github.io/agent-studio/"><img src="https://img.shields.io/github/actions/workflow/status/lomartins/agent-studio/pages.yml?branch=main&label=site&labelColor=101217" alt="Status da publicação do site"></a>
  <img src="https://img.shields.io/github/last-commit/lomartins/agent-studio?label=atualizado&labelColor=101217&color=F5F4EE" alt="Último commit">
  <a href="LICENSE"><img src="https://img.shields.io/badge/licen%C3%A7a-MIT-F5F4EE?labelColor=101217" alt="Licença: MIT"></a>
  <a href="https://github.com/lomartins/thought42"><img src="https://img.shields.io/badge/pesquisa%20profunda-thought42-E3AE3F?labelColor=101217" alt="Skill de pesquisa profunda: thought42"></a>
  <a href="https://github.com/lomartins/agent-studio/stargazers"><img src="https://img.shields.io/github/stars/lomartins/agent-studio?style=flat&logo=github&label=estrelas&labelColor=101217&color=C6F135" alt="Estrelas no GitHub"></a>
</p>

<p align="center">
  <a href="https://lomartins.github.io/agent-studio/mockup.html"><b>Teste o protótipo</b></a> ·
  <a href="https://lomartins.github.io/agent-studio/resumo.html"><b>Leia o resumo</b></a> ·
  <a href="#método"><b>Como funciona</b></a> ·
  <a href="#projeto-irmão-thought42"><b>thought42</b></a>
</p>

![Mockup, tema escuro, pt-BR](docs/assets/mockup-dark-pt.png)

<p align="center"><i>Tombolo, o app que o estudo descreve (mascote: i Esquadro). Um único arquivo HTML: <a href="https://lomartins.github.io/agent-studio/mockup.html">teste online</a> ou abra <code>apps/macos/mockup/index.html</code>.</i></p>

<p align="center">
  <b>7</b> pesquisadores de IA &nbsp;·&nbsp; <b>234 KB</b> de relatório &nbsp;·&nbsp; <b>12</b> ADRs &nbsp;·&nbsp; <b>4</b> auditorias &nbsp;·&nbsp; <b>27</b> produtos lidos ao vivo
</p>

<p align="center"><b>A promessa do Tombolo:</b> uma mudança KMP, ancorada nas versões do seu projeto, rodada no Android e no iOS, revisada por source set e com preço antes de rodar.</p>

## Novidades: v2 auditada

**v2, 2026-12-02: auditada e revisada.** [`v2/FINAL-REPORT.md`](v2/FINAL-REPORT.md) ([no site](https://lomartins.github.io/agent-studio/report-v2.html)) substitui a síntese onde as duas divergem. Quatro auditorias, 27 produtos lidos ao vivo, 51 capturas oficiais analisadas (10 anotadas como figuras) e o kotlinconf-app compilado e rodando num emulador levaram a uma tese nova (uma mudança KMP baseada nas versões do projeto, rodada no Android e no iOS, revisada por source set e com custo mostrado antes de rodar), a um modelo de negócio invertido, a 17 veredictos de ADR e a 26 erratas. Resumo em português: [`v2/RESUMO.md`](v2/RESUMO.md) ([no site](https://lomartins.github.io/agent-studio/resumo.html)).

<details><summary>O que o protótipo mostra</summary>

*O protótipo do Tombolo, o app que o estudo descreve (mascote: i Esquadro): um único arquivo HTML autocontido, tema Studio Dark, pt-BR. Abra [`apps/macos/mockup/index.html`](apps/macos/mockup/index.html) em qualquer navegador ou [teste online](https://lomartins.github.io/agent-studio/mockup.html). Conversas e explorador do projeto ficam em painéis separados; um painel de dispositivo mostra o app em molduras de iPhone e Android, com fluxo de compilar, instalar e abrir; os Ajustes trocam modelo, nove temas (Dracula, Nord, One Dark, GitHub, Solarized, Tokyo Night e outros), idioma (pt-BR, en, es) e mascote.*

</details>

## O que é

Duas coisas no mesmo repositório:

1. **Um harness** (`run.sh`) que divide um brief de pesquisa entre 7 workers de agentes em paralelo e depois roda um worker de síntese sobre o resultado. Tudo fica em disco, então uma queda, um rate limit ou um reboot custam minutos, não a execução inteira.
2. **O primeiro estudo que ele rodou**: uma plataforma de IA para devs KMP no macOS. Chat com agentes que têm limite de rodadas configurável e medidor de custo visível, dispositivos Android e iOS na mesma janela, renderização de UI gerada pelo agente, e interface em pt-BR, en e es.

Troque o `research-brief.md` e o mesmo harness serve a outro tema. Briefs e relatórios estão em inglês; a UI do produto projetado sai em pt-BR (padrão), en e es.

## O que foi pesquisado

O brief fez sete perguntas. Cada uma teve seu worker e sua pasta.

| Trilha | Worker | Pergunta | Resultado principal |
|---|---|---|---|
| [`track-chat-a`](track-chat-a/REPORT.md) | W1 | Como Paperclip e OpenBot constroem o chat de agentes? | OpenBot é PolyForm-Noncommercial: só ideias, nada de código. Paperclip é MIT e reutilizável com atribuição. Nenhum limita rodadas por padrão. |
| [`track-chat-b`](track-chat-b/REPORT.md) | W2 | Como Claude Desktop, Codex e Coucou fazem isso? | Claude Desktop é Electron e já traz drivers de iOS e Android. Codex não tem flag de max-turns. Coucou prova que SwiftUI cobre esse tipo de app. |
| [`track-business`](track-business/REPORT.md) | W3 | Que planos vender sobre Claude, OpenAI e Copilot? | BYOK em todos os planos. Starter US$ 19, Team US$ 39, Enterprise a partir de US$ 79 por assento. Revender capacidade dos provedores exige acordo escrito (termos OpenAI 3.1, Anthropic D.4). |
| [`track-ide`](track-ide/REPORT.md) | W4 | VS Code, Kotlin LSP, Android Studio, Xcode: o que aproveitar? | kotlin-lsp está em alpha e exige aceite de EULA. O MVP não embute editor e usa "Abrir no Android Studio / Xcode" para depurar. |
| [`track-devices`](track-devices/REPORT.md) | W5 | Como embutir dispositivos Android e iOS num app Mac nativo? | Android: AVD headless e polling de adb primeiro. iOS: polling de `simctl` e idb para entrada. Nenhuma API pública da Apple embute a visão do Simulator. |
| [`track-cost`](track-cost/REPORT.md) | W6 | Como controlar custo e latência? | Escritas de cache são cobradas (1,25x e 2x), leituras custam 0,05x a 0,1x. Dinheiro em micro-USD int64. Haiku 5.5 é o padrão, escalonamento por regra. |
| [`track-design`](track-design/REPORT.md) | W7 | Design system, layout, mockup, mascote, i18n da UI | Tokens "pedra + joia" com 58 pares de contraste medidos e 0 falhas WCAG AA. Mascote original Berilo / Beryl (aposentado; o app agora é o Tombolo, com o mascote i Esquadro). 226 chaves de i18n em cada um dos 3 idiomas. |
| [`synth/FINAL-REPORT.md`](synth/FINAL-REPORT.md) | W8 | Reconciliar tudo | Relatório de 234 KB, registro de conflitos, 12 ADRs, 10 specs de marcos e um esqueleto de repositório gerado. |
| [`v2/FINAL-REPORT.md`](v2/FINAL-REPORT.md) | v2 | Um dev KMP trocaria de ferramenta, e de qual? | Tese: baseada nas versões, verificada no Android e no iOS, revisada por source set, com custo. Modelo de negócio invertido; 17 veredictos de ADR, 26 erratas. |

A síntese recomenda um app SwiftUI nativo (macOS 14+), loop de agente próprio que conta rodadas (25 para leitura e chat, 80 para escrita, alterável por sessão com `/rounds N`), um catálogo fechado de 11 componentes nativos de GenUI, e cerca de 40 a 47 dias-júnior para os marcos M0 a M9. A v2 revisa o modelo de negócio, a guarda de orçamento de rodadas e os dois caminhos de dispositivo; veja a seção 10 de [`v2/FINAL-REPORT.md`](v2/FINAL-REPORT.md).

![Visão geral da arquitetura](docs/assets/architecture-overview.svg)

## Método

![Pipeline do método](docs/assets/method-pipeline.svg)

- **7 workers em paralelo mais 1 síntese.** Os workers rodam em ondas de três (`--onda1`, `--onda2`, `--onda3`). A síntese (`--sintese`) só começa com as 7 trilhas prontas.
- **Orçamento por worker.** `--max-turns 500` e 4 horas de relógio para cada worker; 500 turnos e 6 horas na síntese. São tetos, não metas (veja os números abaixo).
- **Isolamento.** Cada worker escreve só na própria pasta `track-*/`: `REPORT.md`, `sources.md`, `findings.json`, `progress.md`.
- **Quadro-negro compartilhado.** `shared/from-track-*.md`, um dono por arquivo. Os workers leem as notas uns dos outros e deixam pedidos e respostas (por exemplo, o design pediu ao cost o contrato do medidor, e o cost respondeu no próprio arquivo).
- **Regras de evidência.** Toda afirmação traz `path:line` em commit fixado, ou id de fonte. Inferência leva `[INFERENCE]` com um comando de validação. O que não foi checado leva `[UNVERIFIED]` e vai para o Apêndice A do relatório.
- **Registro de conflitos.** [`synth/decisions.md`](synth/decisions.md) lista 9 conflitos factuais entre trilhas. Regra: o código-fonte citado vence, o perdedor fica marcado `[SUPERSEDED]`.
- **Retomada pelo disco.** Rode `./run.sh` de novo: trilhas concluídas são puladas, as incompletas recomeçam com o brief inteiro e seguem do próprio `progress.md`, `REPORT.md`, `findings.json` e `shared/`. Erros de cota e rede entram em backoff e tentam sozinhos. O Hermes rejeita troca de modelo em `--continue`, então não se retoma a sessão; o disco é a memória.

### Modelos (flags por execução, config global intocada)

| Worker | Provedor | Modelo | Raciocínio |
|---|---|---|---|
| W1 chat-a, W2 chat-b, W4 ide, W7 design | Anthropic | claude-sonnet-5-5 | high |
| W3 business | Anthropic | claude-haiku-5-5 | medium |
| W5 devices, W6 cost | opencode-go | deepseek-v4-pro | medium |
| W8 síntese | Anthropic | claude-opus-5-5 | xhigh |

## Custo e rodadas

Medido no armazenamento de sessões do Hermes e registrado na seção 2.1 do relatório final. O valor da Anthropic é uma estimativa equivalente a API (o uso rodou em assinatura Max, então não é uma fatura).

| Trilha | Modelo | Chamadas de API | Chamadas de tool | Tokens de saída | US$ est. |
|---|---|---:|---:|---:|---:|
| business | haiku-5-5 | 10 | 10 | 14,7k | 0,02 |
| chat-a | sonnet-5-5 | 16 | 20 | 18,6k | 0,49 |
| chat-b | sonnet-5-5 | 13 | 16 | 11,5k | 0,32 |
| ide | sonnet-5-5 | 109 | 105 | 80,4k | 3,09 |
| devices | deepseek-v4-pro | 28 | 42 | 31,1k | n/d |
| cost | deepseek-v4-pro | 5 | 16 | 4,4k | n/d |
| design | sonnet-5-5 | 91 | 94 | 180,8k | 3,76 |
| síntese | opus-5-5 + sonnet-5-5 | 187 | 108 | 385,5k | 14,79 |
| tentativas anteriores e setup | misto | 206 | 290 | 187,0k | 4,24 |
| **Total** | | **665** | **701** | **914k** | **26,72 + n/d** |

- Cerca de 70,3 M de tokens de entrada, 94% deles leituras de cache.
- O teto de 500 rodadas nunca chegou perto de limitar. O worker mais ativo (a síntese) fez 187 chamadas de API.
- O uso do DeepSeek tem tokens exatos, mas sem valor em USD (assinatura fixa).
- As contagens que cada worker declarou sobre si diferem um pouco; vale a tabela acima, que é a medida.

## Dê uma olhada

| | |
|---|---|
| ![Mockup, tema claro, inglês](docs/assets/mockup-light-en.png) | ![Relatório final renderizado](docs/assets/report.png) |
| Mockup em inglês: rodando no Pixel 8, instalação em andamento | O relatório final renderizado |

## Mapa do repositório

```
research-brief.md        brief mestre do estudo atual
run.sh                   roda tudo: ondas de 3, retry, retomada
status.sh                andamento de todas as trilhas
serve.sh                 prévia local de relatório + mockup (porta 8771)
track-*/                 um worker por pasta (REPORT, sources, findings, progress)
shared/                  quadro-negro: from-track-*.md, from-orchestrator.md, from-synth.md
synth/                   FINAL-REPORT.md, decisions.md (registro de conflitos), sections/
v2/                      auditoria do estudo: FINAL-REPORT.md, RESUMO.md, auditorias, mercado, capturas, runtime
kmp-ai-studio/           esqueleto do produto gerado: 12 ADRs, 10 specs, 4 pacotes Swift (78 testes)
apps/macos/mockup/       protótipo HTML autocontido (W7)
logs/                    logs brutos dos workers
docs/                    site do GitHub Pages (gerado por scripts/build-docs.py)
```

## Uso

```bash
./run.sh                      # tudo, em ondas
./run.sh --onda1              # uma onda (também --onda2, --onda3, --sintese)
FORCE=1 ./run.sh --onda1      # refaz uma onda já concluída
MAX_ATTEMPTS=100 RETRY_BASE=300 ./run.sh   # ajusta o backoff
./status.sh                   # onde estamos
tail -f logs/*.log
./serve.sh                    # relatório + mockup em http://localhost:8771
```

Para pesquisar outro tema, troque `research-brief.md` e as definições de trilha no `run.sh`. Execuções profundas consomem muitos tokens: acompanhe `status.sh` e os logs de custo por trilha.

## Publicar o site (GitHub Pages)

A pasta `docs/` é o site: página inicial, relatório final, mockup e os 7 relatórios de trilha. O workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) faz o deploy.

1. Crie o repositório no GitHub e faça push da `main`.
2. No repositório, abra Settings, depois Pages, e defina Source como **GitHub Actions**.
3. O próximo push na `main` que tocar em `docs/` publica. Também dá para rodar o workflow à mão na aba Actions.
4. O site fica em `https://<usuario>.github.io/<repo>/`.

Para regenerar as páginas depois de mudar um relatório: `pip install markdown && python3 scripts/build-docs.py`.

## Projeto irmão: thought42

<a href="https://github.com/lomartins/thought42"><img src="https://raw.githubusercontent.com/lomartins/thought42/main/assets/mark.svg" alt="Marca do thought42: o Pensador Profundo, um computador dourado que mostra 42" width="112" align="left"></a>

**Seu agente responde rápido demais. O [thought42](https://github.com/lomartins/thought42) faz ele pesquisar primeiro.** O nome vem do Pensador Profundo, cuja resposta "42" não serviu para nada porque ninguém sabia a pergunta. É uma Agent Skill para Claude Code, Codex, Cursor, OpenCode, Gemini CLI e Hermes: encontra a pergunta real, lê fontes primárias, argumenta contra si mesma e responde com níveis de confiança e citações conferidas. A mesma regra deste estudo: primeiro a evidência, depois o veredito.

<br clear="left">

## Limites do estudo

- Não havia Mac disponível: `simctl`, idb, ScreenCaptureKit e o build do app SwiftUI não foram testados. Toda afirmação de runtime iOS leva `[INFERENCE]`.
- O kotlin-lsp exige aceite de EULA; os termos de terceiros do Copilot e os audit logs do Claude Team não foram verificados.
- Preços e termos de planos valem para 2026-12-02. Confira de novo antes de depender deles.
- A v2 mediu o Android num host Linux com emulador em renderização por software. Os números de runtime do iOS ainda precisam de um Mac: `zsh v2/runtime/mac-validate.sh --with-idb`.

Lista completa: Apêndice A de [`v2/FINAL-REPORT.md`](v2/FINAL-REPORT.md); a lista da v1 é o Apêndice A de [`synth/FINAL-REPORT.md`](synth/FINAL-REPORT.md).

## Licença

Código, relatórios e diagramas: [MIT](LICENSE). As exceções estão em [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md):

- **Marca Tombolo.** O nome Tombolo, o logo e os mascotes (o i Esquadro e os rascunhos anteriores) são trabalho original e continuam reservados; a MIT não os cobre.
- **App do KotlinConf.** O projeto de demonstração do protótipo embute arquivos do [JetBrains/kotlinconf-app](https://github.com/JetBrains/kotlinconf-app) no commit `146e891`, sob Apache-2.0.
- **Capturas de tela.** As capturas e figuras de produtos de terceiros em `v2/` ilustram a pesquisa; os produtos pertencem aos seus donos.

Outros projetos são citados só como referência (OpenBot é PolyForm-Noncommercial; a arte do Coucou não é licenciada para reuso). O protótipo não reutiliza código nem arte deles.

---

<p align="center">
  <b>Se este estudo te poupou uma semana de pesquisa, deixe uma ⭐.</b><br>
  As estrelas ajudam outros devs Kotlin Multiplatform a encontrar o projeto.<br><br>
  <a href="https://github.com/lomartins/agent-studio/stargazers"><img src="https://img.shields.io/github/stars/lomartins/agent-studio?style=social" alt="Dar uma estrela ao agent-studio no GitHub"></a>
</p>
