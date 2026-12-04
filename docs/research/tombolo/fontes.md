# Fontes e trilha de evidência

Consulta pública em 04/12/2026. Cada ID remete ao trecho usado, não a uma recomendação do fornecedor. Links de código apontam à revisão lida; os guias vivos podem mudar. Para os artigos, o DOI identifica a publicação e o link abre o texto integral. As decisões e ensaios propostos nos capítulos não são resultados medidos.

## Fontes mobile

Consulta em 04/12/2026. O [estudo de diagnóstico mobile](observabilidade.md) cita as referências numeradas no ponto de uso e traz o índice completo. A tabela abaixo destaca os limites que mais mudam uma decisão de produto.

| Pergunta | Onde conferir | Evidência que limita a conclusão |
|---|---|---|
| Posso recuperar a causa no Android? | [ApplicationExitInfo](https://developer.android.com/reference/android/app/ApplicationExitInfo?hl=en) · [ActivityManager](https://developer.android.com/reference/android/app/ActivityManager?hl=en) | Histórico do UID e buffers limitados. O trace pode pertencer a um ANR anterior; um tombstone pode não estar mais disponível. |
| Onde termina o alcance das lojas? | [Atualização dos metric sets](https://developers.google.com/play/developer/reporting/metricset-intro) · [Diagnósticos por assinatura](https://developer.apple.com/documentation/appstoreconnectapi/power-and-performance-metrics-and-logs.md) · [Feedback TestFlight](https://developer.apple.com/documentation/appstoreconnectapi/beta-feedback-crash-submissions.md) | Play expõe o último período disponível por granularidade. A Apple distingue métricas agregadas, logs de assinatura e logs ligados a feedback beta. |
| Tenho um indício ou um diagnóstico do SO? | [Crashes Organizer](https://developer.apple.com/documentation/xcode/acquiring-crash-reports-and-diagnostic-logs.md) · [Jetsam](https://developer.apple.com/documentation/xcode/identifying-high-memory-use-with-jetsam-event-reports.md) · [MetricKit](https://developer.apple.com/documentation/metrickit.md) | O Organizer não entrega todos os tipos de término; jetsam não tem backtrace e MetricKit entrega ao app, com cadências distintas para métrica e diagnóstico. |
| Como ler Crashlytics sem confundir SDK e exportação? | [Referência REST](https://firebase.google.com/docs/reference/crashlytics/rest) · [Listagem de eventos](https://firebase.google.com/docs/reference/crashlytics/rest/v1alpha/projects.apps.events/list) · [Exportação BigQuery](https://firebase.google.com/docs/crashlytics/bigquery-export.md) | A REST v1alpha oferece eventos e relatórios. A tabela SQL tem configuração, relógio e permissões próprios. |
| Que parte do contexto RUM pode faltar? | [Android](https://docs.datadoghq.com/error_tracking/frontend/mobile/android.md) · [iOS](https://docs.datadoghq.com/error_tracking/frontend/mobile/ios.md) · [Pesquisa RUM](https://docs.datadoghq.com/api/latest/rum/search-rum-events.md) · [Retenção](https://docs.datadoghq.com/data_security/real_user_monitoring.md) | Uma sessão não amostrada pode ocultar o crash. Watchdog no iOS é inferido. Recursos HTTP podem expirar antes do erro. |
| Quando considerar alternativas? | [Sentry: eventos por issue](https://docs.sentry.io/api/events/list-an-issues-events.md) · [OpenTelemetry Android](https://opentelemetry.io/docs/platforms/client-apps/android) · [OpenTelemetry Swift](https://opentelemetry.io/docs/languages/swift) | Sentry oferece leitura de eventos; OpenTelemetry oferece instrumentação. Escolher e autorizar o backend de consulta é uma decisão separada. |

As fontes P/H/C/R/A abaixo pertencem ao estudo de bots e mantêm seus IDs. As referências D foram preservadas como histórico do estudo anterior; não são a base para inferir suporte mobile.

## Produtos e contratos públicos

### P1

[Grok: Automations](https://x.ai/news/grok-automations). Seções sobre recorrência, conversa por execução e notificação; o exemplo de interface é editorial, não um teste de conta.

### P2

[xAI: Deferred Chat Completions](https://docs.x.ai/developers/advanced-api-usage/deferred-chat-completions). Entrega posterior por identificador; não descreve disparos recorrentes.

### P8

[Grok Agent SDK: Schedules and reminders](https://docs.grok.com/build/agents-window/agent-sdk/reference/schedules). Tabela de escopo, sessão e cadência; ver também as condições do modo de hospedagem.

### P3

[OpenAI Help: Scheduled tasks in ChatGPT](https://help.openai.com/en/articles/10291617-tasks-in-chatgpt). Criação, acesso a arquivos, pausa, notificações, consumo sem atualização e limite do compartilhamento local.

### P4

[OpenAI: Automations, rota do Codex](https://developers.openai.com/codex/app/automations.md). Destino consultado: Scheduled tasks. Trechos sobre execução local, worktrees, caixa de revisão e sandbox.

### P7

[OpenAI: Cloud environments](https://developers.openai.com/codex/environments/cloud-environments). O guia distingue trabalho em workspace de nuvem de trabalho no computador da pessoa.

### P5

[OpenBot: índice oficial do projeto](https://openbot.run/llms.txt). Identidade do aplicativo, persistência por agente e referência à licença do repositório nightly-labs.

### R1

[OpenBots.Studio: README histórico](https://github.com/js0007/OpenBots.Studio/blob/dff4601557284dab071dc20a155d5563c89e2185/README.md#L1-L2). Autodescrição como estúdio de desenvolvimento de RPA. Evidência histórica de identidade, não de oferta comercial atual.

## Agendas abertas e contraponto operacional

### H3

[Hermes Agent: Scheduled Tasks (Cron)](https://hermes-agent.nousresearch.com/docs/user-guide/features/cron). Interface de gestão por linguagem natural e limite de criação recursiva.

### C3

[OpenClaw: Automations](https://docs.openclaw.ai/automation/cron-jobs). Persistência, despertar do agente, destinos e acesso ao histórico.

### H1

[Hermes: cron/missed_runs.py](https://github.com/NousResearch/hermes-agent/blob/d98a2edff3094c7cd15f2378029601ee2bebda15/cron/missed_runs.py#L88-L115). Linhas 21–60 e 88–115: contagem limitada, fuso da regra e decisão entre pular e condensar perdas.

### H2

[Hermes: cron/occurrences.py](https://github.com/NousResearch/hermes-agent/blob/d98a2edff3094c7cd15f2378029601ee2bebda15/cron/occurrences.py#L9-L54). Linhas 9–54: identidade temporal e consulta de conclusão vinculada à tarefa.

### C2

[OpenClaw: src/cron/service/timer-runnable.ts](https://github.com/openclaw/openclaw/blob/79fe1337a5b6e8eb2860ecb3fb67b645cea30ed2/src/cron/service/timer-runnable.ts#L26-L76). Linhas 26–76, 85–105 e 141–146: recuperação, admissão e espera entre tentativas.

### P9

[Kubernetes: CronJob](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/). Seção Job creation: nem ausência nem duplicata são impossíveis; recomendação de Jobs idempotentes.

## Papers primários

### A4

[Birrell e Nelson: Implementing Remote Procedure Calls](https://cs.cmu.edu/~gibbons/15-712/papers/birrell84.pdf). Texto integral, §§3.1–3.2. ACM Transactions on Computer Systems, 1984, DOI 10.1145/2080.357392.

### A3

[Saltzer, Reed e Clark: End-to-End Arguments in System Design](https://web.mit.edu/Saltzer/www/publications/endtoend/endtoend.pdf). Texto dos autores no MIT, tópicos Delivery guarantees e Duplicate message suppression. Publicação em ACM TOCS, 1984, DOI 10.1145/357401.357402.

## Plataforma e runtime

### D13

[Python: subprocess](https://docs.python.org/3/library/subprocess.html). Contrato de returncode em POSIX. Exemplo de API de observação, não convenção universal de códigos de shell.

### D14

[Microsoft: GetExitCodeProcess](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getexitcodeprocess). Valores de saída, incluindo exceção não tratada; verificar se o processo já terminou.

### D15

[Kernel Linux: cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html). Controlador de memória, memory.events, definição de oom_kill; unidade observada é o cgroup.

### D7

[Electron: RenderProcessGoneDetails](https://www.electronjs.org/docs/latest/api/structures/render-process-gone-details). Enumeração de causas para perda de renderer; diferencia OOM de descarte preventivo.

### D8

[Tauri: Process Model](https://v2.tauri.app/concept/process-model/). Core e webviews, fronteira de IPC e motores por SO. Diagrama oficial conferido localmente; não reproduzido.

### D11

[Oracle: Fatal Error Log do HotSpot](https://docs.oracle.com/en/java/javase/21/troubleshoot/fatal-error-log.html). Conteúdo potencialmente sensível: seção VM Arguments and Environment Variables.

## Fornecedores e pipeline

### D17

[Datadog: C / C++ Crash Reporting](https://docs.datadoghq.com/real_user_monitoring/application_monitoring/cpp/error_tracking.md). Tipos de falha por SO, persistência para o próximo lançamento e agrupamento.

### D18

[Datadog: Electron Crash Reporting](https://docs.datadoghq.com/real_user_monitoring/application_monitoring/electron/error_tracking.md). Separação main/renderer; tratamento de caminhos e mapas JS por serviço e versão.

### D26

[Datadog: Electron Setup](https://docs.datadoghq.com/real_user_monitoring/application_monitoring/electron/setup.md). Requisitos de versão e sistemas suportados pelo SDK.

### D20

[Datadog: Electron Troubleshooting](https://docs.datadoghq.com/real_user_monitoring/application_monitoring/electron/troubleshooting.md). Limites de descarte em beforeSendRum, inclusive eventos de crash nativo.

### D19

[Datadog: Kotlin Multiplatform Setup](https://docs.datadoghq.com/real_user_monitoring/application_monitoring/kotlin_multiplatform/setup.md). Requisitos Android e iOS do SDK; não é uma declaração de suporte desktop.

### D16

[Firebase: Crashlytics para plataformas Apple](https://firebase.google.com/docs/crashlytics/ios/get-started). Caso específico de macOS e fase de build para símbolos dSYM.

### D25

[Firebase: Crashlytics para web](https://firebase.google.com/docs/crashlytics/web/get-started). Preview para erros web; requisitos de faturamento e serviços envolvidos.

### D4

[Firebase: configuração do SDK C++](https://firebase.google.com/docs/cpp/setup). Lista de bibliotecas funcionais na seção Available libraries (desktop), distinta do guia Apple.

### D5

[OpenTelemetry: Components](https://opentelemetry.io/docs/concepts/components/). Collector como receptor/processador/exportador; contexto e propagação entre processos.

### D21

[OpenTelemetry Java](https://opentelemetry.io/docs/languages/java/). Sinais disponíveis e escopo da instrumentação da JVM.

### D9

[OpenTelemetry Collector: Resiliency](https://opentelemetry.io/docs/collector/resiliency/). Fila, limites, retry e armazenamento persistente; envio não é garantia de retenção ilimitada.

### D6

[Sentry Native: repositório do SDK](https://github.com/getsentry/sentry-native). Requisitos de plataforma e restrições do backend Crashpad; conferir a build distribuída.

### D27

[Sentry: Electron](https://docs.sentry.io/platforms/javascript/guides/electron/). Inicialização em main e em cada renderer.

### D24

[Sentry: Java](https://docs.sentry.io/platforms/java/). Kotlin e outros clientes JVM; classes de eventos observadas.

### D22

[Sentry: Debug Information Files](https://docs.sentry.io/platforms/native/data-management/debug-files/). Formatos e conteúdo potencial dos arquivos de símbolos, incluindo caminhos.

[Voltar à síntese](README.md)
