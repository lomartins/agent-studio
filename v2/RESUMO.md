# agent-studio, estudo v2: resumo em português

Data: 2 de dezembro de 2026. Relatório completo, em inglês: `FINAL-REPORT.md` (seções 1 a 13 e apêndices A a C).
Onde a v2 contradiz a v1 (`synth/FINAL-REPORT.md`), vale a v2; a v1 fica no repositório como registro.

## O que a v2 fez

A v1 (sete trilhas e uma síntese) foi construída quase só a partir de documentação e código. Faltavam três coisas:
análise visual dos produtos estudados, um argumento de produto no sumário executivo e um mockup que cobrisse os
requisitos. A v2 fez, no mesmo dia:

- auditoria crítica de todas as trilhas e da síntese, com quatro auditores em paralelo; os 78 testes Swift da v1 passam,
  mas 2 de 4 mutações sobreviveram (aprovação sem handler vira "permitir"; checagem de chave proibida no GenUI);
- reverificação ao vivo de alegações, preços e termos de uso, com URL e data em cada linha;
- 51 capturas oficiais de 21 produtos, analisadas imagem por imagem, com 10 figuras anotadas;
- medições reais no app `JetBrains/kotlinconf-app` num emulador Android;
- um script para validar o lado iOS num Mac (`runtime/mac-validate.sh`), ainda não executado.

## Para quem, e qual o problema

Dev Kotlin Multiplatform, em geral vindo do Android, trabalhando num Mac. Ele muda Kotlin compartilhado e precisa ver o
resultado no Android e no iOS. Hoje isso exige Android Studio com o agente dele, Xcode 27 com os agentes dele e, muitas
vezes, um agente de terminal (Claude Code ou Codex). Cada um verifica uma plataforma, ou nenhuma.

## O que já virou básico (não diferencia)

Chat com linha do tempo de ferramentas; cartão de mudanças com +/- e desfazer; aprovações; modo plano; seletor de
modelo com chave própria (BYOK) e modelos locais; sessões paralelas com status; hospedar agentes de terceiros via ACP
(JetBrains, Zed e Xcode 27 já fazem); arquivos de regras.

## Três fraquezas comprovadas dos concorrentes

1. **Verificação de uma plataforma só.** Android Studio verifica no Android; Xcode 27 e o painel do Claude Code
   verificam no iOS. Nenhuma das 51 capturas mostra Android e iOS juntos.
2. **APIs desatualizadas.** Agentes escrevem Kotlin, Compose e Gradle obsoletos; é a dor mais citada na amostra
   (9 fontes, 5 delas de KMP).
3. **Custo invisível antes de rodar.** 0 de 51 capturas mostram dinheiro por turno; o mais perto é o Kiro com "créditos estimados". Fora da amostra, o Cline soma o custo da tarefa enquanto ela roda; nenhuma das 51 mostra estimativa antes.

## A tese

"A mudança KMP em que você pode confiar": baseada nas versões do seu projeto, verificada no Android e no iOS, revisada
por source set e com o custo mostrado antes de rodar.

- **Fundamentada:** índice de versões do projeto (catálogo, versões resolvidas, fontes e KDoc das bibliotecas, mapa
  expect/actual, API visível do Swift), além de arquivos fixados e regras.
- **Verificada nas duas plataformas:** um único "Run" compila, instala, abre e captura evidência no emulador Android e
  no simulador iOS, e devolve um resultado estruturado ao agente.
- **Revisada por source set:** mudanças agrupadas em commonMain, androidMain, iosMain e testes, com expect e actual lado
  a lado, visualizador só leitura com KDoc e checkpoint por turno.
- **Com custo:** faixa em dólar antes de rodar, gasto por turno depois e teto de orçamento ligado por padrão.
- **Neutra quanto ao agente:** harness próprio com chave do usuário e modelos locais, mais cliente ACP para agentes que
  o dev já tem (Claude Agent, Codex, Copilot CLI, Gemini CLI, OpenCode). O app nunca guarda credenciais de assinatura.

O que não é: não é IDE nem editor (abre o Android Studio ou o Xcode quando preciso); só macOS; sem revenda de tokens;
sem menus de GenUI ou de playground de código.

## Modelo de negócio: invertido

A v1 cobrava US$ 19, 39 e 79 por assento em cima da conta de tokens do próprio usuário, com um pool de créditos
gerenciado como margem. Isso não se sustenta: JetBrains AI Pro custa US$ 10 por mês e já hospeda Claude Agent, Codex e
Junie; Copilot Pro custa US$ 10; o agente do Android Studio é gratuito com chave própria; o Coucou Cloud custa US$ 9 por
mês; e os termos da Anthropic e da OpenAI vedam revender ou intermediar uso de modelo.

Novo plano: beta gratuito (chave própria e ACP); depois testar um Pro individual de cerca de US$ 8 a 10 por mês e um
Team de cerca de US$ 15 a 20 por assento (regras e políticas compartilhadas, auditoria, orçamentos). São hipóteses até
5 a 10 equipes KMP confirmarem num piloto de 14 dias.

## Medições (Linux com KVM, emulador Pixel 7, kotlinconf-app)

| Medida | Resultado |
|---|---|
| Build incremental após editar um arquivo de commonMain | 10,7 s |
| Instalação do APK (51 MB) | 0,5 s |
| Abertura a frio do app | cerca de 1 s |
| Ciclo editar, compilar, instalar, abrir | cerca de 12 a 13 s |
| Build do zero | 68 s |
| Quadros ao vivo do emulador via gRPC | cerca de 45 por segundo; toque até o quadro em 31 ms |
| `adb screencap`, o caminho que a v1 previa para a primeira semana | cerca de 1,3 quadro por segundo |
| Memória: build e emulador | cerca de 6 GB mais 3 a 4 GB |

Nada do iOS foi medido (não havia Mac acessível). Até o `mac-validate.sh` rodar, todo número de iOS é estimativa.

## Decisões (ADRs)

- **Revertidas:** 0007 (modelo de negócio); 0010 em partes (tokens semânticos para 10 temas, mascote Berilo).
- **Revisadas:** 0002 (vários chats, estado por conversa); 0003 (orçamento em dólar antes do limite de rodadas); 0004
  (cartões a partir de resultados tipados); 0005 (gRPC desde o primeiro dia); 0006 (o Xcode 27 trocou o Simulator.app
  pelo Device Hub; o caminho do iOS será escolhido depois de um spike); 0009 (preço desconhecido bloqueia).
- **Mantidas:** 0001 (app nativo, condicionada a um spike de markdown em streaming), 0008, 0011 e 0012 (com
  visualizador só leitura).
- **Novas:** 0013 hospedagem de agentes, 0014 Run plan, 0015 índice de versões, 0016 revisão por source set,
  0017 aprovações que falham fechadas.

## Esforço e ordem de trabalho

- A v1 dizia 40 a 47 dias de um júnior. A v2 estima 125 a 168 pessoa-dias até um beta fechado sem cobrança, para uma
  equipe que não usa agentes; cobrança soma 15 a 25.
- Construindo com agentes de código: 230 a 375 rodadas de agente e cerca de 41 a 51 horas de atenção de quem dirige.
  As constantes desse modelo ainda não foram calibradas para este tipo de trabalho.
- Ordem: duas semanas de spikes (quadros do iOS, índice de versões, host ACP); um benchmark de 10 tarefas KMP contra um
  agente de terminal e o agente do JetBrains ou do Android Studio; seguir só se o loop ganhar com folga (proposta: 20%
  a mais de acerto verificado no aparelho ou 30% a menos de tempo); então construir e fazer o piloto.

## Maiores riscos

JetBrains fechar a lacuna com verificação de iOS dirigida por agente; captura do iOS quebrar a cada versão do Xcode;
termos dos provedores mudarem; mercado pequeno (o número de devs KMP não é publicado); carga de memória no Mac;
"aparece certo na tela" não significar "está correto"; aprovações da v1 que falham abertas.

## Próximos passos

1. Rodar `runtime/mac-validate.sh` num Mac com Xcode 27.
2. Fazer os spikes e o benchmark antes de construir a casca do app.
3. Pedir à Anthropic confirmação por escrito sobre hospedar o Claude Code instalado pelo usuário, e solicitar o client
   ID do "Sign in with ChatGPT".
4. Recrutar 5 a 10 equipes KMP para o piloto.
