# Diagnóstico de crashes e erros de apps Android e iOS

**Qual falha desta versão do app merece investigação primeiro, e que evidência falta para agir?** Essa é a pergunta do Tombolo. O dispositivo observa, o SDK registra o que foi instrumentado e o provedor reúne o que recebeu. O Tombolo analisa evidência autorizada; não monitora a si mesmo nem ganha acesso a um app por conhecer seu pacote ou bundle ID.

**Recomendação:** começar com importação local de um resumo sanitizado, sem conta. Para produção, aproveitar a fonte que o time já tem. Preferir Crashlytics quando a pergunta for «qual falha se repetiu nesta build?»; escolher Datadog Mobile RUM com Error Tracking quando for importante relacionar erro, tela e requisição. Antes de adicionar um SDK, verificar se os dados da loja já respondem à pergunta. Nenhum conector, SDK ou caso de teste foi implementado ou executado para este estudo. Documentação primária consultada em 04/12/2026.

## Três entradas, três limites

| Entrada | Quem produz e quem autoriza | O que o Tombolo deve aceitar |
|---|---|---|
| QA local, build própria | A equipe de desenvolvimento escolhe o dispositivo de teste e o app. No Android, Logcat mostra a exceção e a pilha durante a sessão.[1] No iOS, o sistema produz o relatório; o Xcode permite consultar diagnósticos de um dispositivo autorizado.[9] | Um caso por vez, identificando build e origem: emulador/simulador ou dispositivo físico. Usar o simulador para triagem de código; não tratá-lo como prova de pressão de memória ou comportamento da frota. |
| Importação manual | O responsável pelo app seleciona o artefato e o sanitiza na origem. Ter um arquivo não concede permissão de consultar o aparelho ou a conta que o gerou. | Prévia local dos campos permitidos. Um resumo pode comprovar uma ocorrência, mas não prevalência; sem denominador, não calcular taxa. Sem build, não tentar adivinhar símbolos. |
| Produção | O dono instrumenta o app distribuído ou concede leitura dos dados que a loja/provedor já coletou. MetricKit entrega ao próprio app; não entrega ao Tombolo por conta própria.[12] | Dataset ou API somente leitura, restritos ao app autorizado. Mostrar período realmente disponível, lacunas e fonte. Sem autorização: «fonte não conectada», nunca «zero falhas». |

**Android em QA.** Em API 30+, o app pode consultar `getHistoricalProcessExitReasons` para seu UID; o histórico é circular e limitado. Outro UID exige permissão privilegiada, fora do escopo.[3]
`ApplicationExitInfo.getTraceInputStream()` pode trazer o trace de ANR e, desde API 31, o tombstone protobuf de `REASON_CRASH_NATIVE`; pode retornar nulo. Um trace pode ser de ANR anterior que se recuperou, não do término atual.[2]
Cruzar razão, processo, build e intervalo. Não solicitar privilégios extras nem assumir acesso a diretórios de traces ou tombstones do sistema.

**iOS em QA.** Começar pela build reproduzida no Xcode; guardar a distinção entre exceção vista no depurador e relatório de término do sistema. Em iOS 15+, relatórios de crash podem ser lidos no formato JSON `.ips`.[35]
Usar o relatório do app no dispositivo de QA, inclusive quando faltar no Organizer. Jetsam identifica a vítima sob pressão de memória e não traz pilhas de threads; watchdog tem motivo de término próprio. Não inferir nenhum dos dois só porque o app sumiu.[9][10][36]

## Matriz de sinais: o que permite afirmar

«Não coberto» significa que esta rota não sustenta a conclusão, não que o erro seja impossível. **Evento** descreve uma ocorrência; **taxa/contador** não identifica sozinho uma pessoa, sessão ou stack; **indício** não deve virar causa confirmada.

### Android

| Fonte | Fatal / não fatal | ANR ou pausa | OOM / término do SO | Rede e desempenho |
|---|---|---|---|---|
| QA: Logcat e histórico do SO | Exceção não tratada ou crash nativo com relato correspondente; exceção capturada só se registrada. | Razão ANR e trace, se ainda disponível. Uma UI lenta não prova ANR.[1][2] | `OutOfMemoryError` observado é falha de alocação da VM; `REASON_LOW_MEMORY` é morte pelo sistema. Nem todo aparelho distingue LMK de `SIGKILL`; sinal isolado não fecha causa.[2] | Só as medições da build de teste, não tráfego da frota. |
| Play Console / Android vitals | Taxas de crash; issues agrupadas e relatos recebidos. O filtro admite `NON_FATAL`, não significa captura de toda exceção tratada do app.[5][7] | Taxa de ANR e recorte percebido pelo usuário; manter o denominador de usuários do Play.[6] | Taxa de LMK percebido pelo usuário; não é lista de OOM por sessão.[8] | Métricas específicas, como início lento; não é histórico de requisições.[5] |
| Crashlytics | Kotlin/Java: fatal automático e `recordException` para tratado. C/C++ via integração NDK e símbolos próprios.[16][18] | ANRs em Android 11+, enviados na próxima abertura. Play e Crashlytics podem divergir mesmo na mesma versão.[20] | Um OOM com exceção registrada não cobre kills sem evento; não inferir LMK pela ausência de crash. | Exceção de rede pode ser registrada; não é duração de todas as requisições.[16] |
| Datadog RUM / Error Tracking | SDK Android para Kotlin/Java; erro tratado via `addError`. Crash C/C++ requer módulo NDK habilitado.[24][46] | ANR fatal via histórico em API 30+ na reabertura; abaixo disso, o SDK pode sinalizar bloqueio, não confirmar ANR fatal. A configuração de não fatais varia pela API.[24] | Usar a evidência do SO para LMK; erro de memória ou sessão interrompida não bastam. | Recursos instrumentados trazem duração e status; relacionar à view somente se registrada.[37] |
| Sentry / OpenTelemetry | Sentry Android tem SDK Java/Kotlin e integração NDK; símbolos são necessários para resolver frames nativos.[30][39] | Sentry usa vigia abaixo do Android 11 e histórico do SO a partir do 11. O agente OTel Android tem instrumentação de ANR e exceções não tratadas; um span não é um laudo de término do SO.[44][33] | Sem razão oficial, manter «indeterminado». | Sentry ou spans OTel para operações instrumentadas; não pressupor que todos os requests foram observados.[30][33] |

### iOS

| Fonte | Fatal / não fatal | Hang / watchdog | OOM / jetsam | Rede e desempenho |
|---|---|---|---|---|
| Dispositivo próprio / Xcode | Relatório `.ips` do processo; erro Swift tratado ou `NSError` não é automaticamente um crash.[35][17] | Hang pode recuperar. Watchdog confirmado requer motivo de término no relatório do sistema.[36] | Jetsam: localizar o processo encerrado e a razão; sem backtrace da thread culpada.[10] | Instrumentação de QA descreve apenas a sessão local. |
| Xcode Organizer / App Store Connect | Crashes compartilhados da App Store e crashes do TestFlight; não é feed de erros tratados.[9] | Organizer agrega hangs de amostra estatística; taxa de hang mede tempo sem resposta, não contagem de ANRs. O Crashes Organizer não inclui relatórios de watchdog.[15][9] | Jetsam também fica fora do Crashes Organizer.[9] | Métricas de energia/performance por app/build e logs de assinaturas disponíveis; não são spans de cada requisição.[13] |
| MetricKit no app | Diagnóstico de crash quando entregue ao app; não é logger de erros de negócio.[12] | Diagnósticos de hang e contagem de saídas por watchdog; contador não identifica qual sessão sofreu o término.[15][40] | Contador de saídas por limite de memória não substitui relatório jetsam individual.[40][10] | Métricas do período anterior, não um trace de rede por chamada.[12] |
| Crashlytics | SDK Apple para Swift/Obj-C; crash automático, e erro não fatal registrado explicitamente com `record(error:)` / `recordError:`.[17] | Não atribuir hang ou watchdog só com esse feed de exceções. | Não converter ausência de crash em jetsam. | Registrar erro tratado não produz um histórico de latência HTTP.[17] |
| Datadog RUM / Error Tracking | Crash reporting iOS, exemplos Swift/Obj-C, erros tratados via monitor RUM; as APIs Obj-C de RUM estão em `DatadogRUM`.[25][29][47] | Hang por limiar configurável, inclusive recuperado; watchdog opcional inferido na abertura seguinte por exclusão de outras causas. Não rotular como laudo Apple.[25] | Pressão ou aviso de memória é indício; não identifica a vítima de jetsam. | Recursos RUM com status e duração; a cobertura depende do que foi instrumentado e retido.[38][42] |
| Sentry / OpenTelemetry | Sentry Apple coleta erros e crashes; para Swift, OTel oferece telemetria de operações, não equivalência ao crash reporter Apple.[31][34] | Sentry documenta hangs e inferência de watchdog para o app em primeiro plano.[31][45] | Inferência do SDK não substitui a razão do sistema. | Usar spans para latência de operações conhecidas, com um backend para consulta.[34] |

**Nota KMP.** A build Android pode combinar Kotlin/JVM e bibliotecas C/C++; a de iOS requer símbolos do binário Apple e dos frameworks afetados. Não reutilizar `mapping.txt` no iOS. O Datadog documenta SDK KMP para os dois alvos e exige Kotlin 2.0.20+ se o crash tracking iOS estiver habilitado.[26] Para Crashlytics, o suporte confirmado aqui é o dos SDKs por plataforma, não um contrato único para exceções do `commonMain`.[16][17] Validar o limite Kotlin/Native ↔ Swift numa build de distribuição antes de anunciar cobertura do código compartilhado.

## Produção: onde ler e quão recente é a resposta

| Fonte | Superfície de leitura autorizada | O que mostrar ao analista |
|---|---|---|
| Crashlytics | REST **v1alpha**: `projects.apps.events.list` é paginado e admite `readMask`; `issues.get` consulta uma issue conhecida e `reports.get` retorna resultados calculados. Não supor `issues.list` nem usar endpoints de escrita.[21][22] | Filtro de eventos entre agora e 90 dias atrás; relatório pode agregar por hora, dia ou intervalo inteiro. Resolução horária não é SLA de entrega. Um não fatal pode aguardar nova abertura.[22][43][16] |
| Crashlytics → BigQuery | Alternativa analítica: o dono habilita a exportação; o leitor consulta uma tabela ou, preferencialmente, uma view sanitizada via SQL. **Não é a API de issues**, nem ativar exportação concede acesso ao dataset.[23] | Lote diário; primeira carga pode levar até 48 h. Streaming opcional quase em tempo real, indisponível no Spark e no sandbox; tabela realtime sem backfill. Não somar lote e streaming sem deduplicar.[23] |
| Datadog | Ingestão com SDK/client token não é consulta. `POST /api/v2/rum/events/search` pesquisa eventos com paginação e permissão `rum_apps_read`. `POST /api/v2/error-tracking/issues/search` pesquisa grupos; OAuth `error_tracking_read`, até 100 issues por estado.[27][28] | Só dados ingeridos. Crashes Android anteriores à inicialização, sem view elegível ou fora da amostra podem não aparecer.[24] Retenção padrão de produção: erros/views/sessões 30 dias, recursos/long tasks 15 dias. Um crash ainda pode existir sem seu contexto de rede.[42] |
| Play Developer Reporting API | `v1beta1`: consultar `crashRateMetricSet` / `anrRateMetricSet`; `errorIssues:search` para grupos, `errorReports:search` para relatos recebidos. Não confundir consulta de taxa com amostra individual.[5][7] | População que permite coleta; a taxa usa usuários distintos. Ler `freshnessInfo` da granularidade suportada antes de comparar janelas; não presumir que a hora corrente esteja completa.[4][6] |
| Apple | Organizer é interface de análise, não API para espelhar. App Store Connect oferece métricas por app/build, assinaturas por build e logs anonimizados de uma assinatura. Há leitura específica do crash log de uma submissão de feedback TestFlight; não generalizar para todo `.ips` de produção.[9][13][41] | Crashes App Store dependem de compartilhamento; no TestFlight o compartilhamento de crashes é automático. Para métricas de produção, a Apple orienta esperar alguns dias; cada métrica tem limiar de uso. «Amostra insuficiente» é diferente de zero.[9][14] |
| MetricKit | Framework local, sem endpoint remoto universal de leitura. Se o app optar por encaminhar resumos, o leitor precisa de uma exportação ou backend do dono.[12] | Métricas das últimas 24 h, no máximo uma entrega diária ao app; em iOS 15+, diagnósticos chegam imediatamente **ao app**, não ao painel remoto.[12] |
| Sentry / OpenTelemetry | Sentry permite listar eventos vinculados a uma issue, com credencial de leitura; o DSN do SDK não é a autorização do leitor.[32] OTel exporta sinais ao destino configurado: a consulta, retenção e disponibilidade dependem desse backend, não do protocolo OTLP.[33][34] | Indicar se o registro é evento, issue ou span e a última janela lida. Não oferecer histórico completo sem conhecer retenção, filtros e amostragem. |

Em qualquer integração proposta, separar **hora da ocorrência**, **último dado disponível** e **hora da consulta**. Se a fonte não declarar atraso ou cobertura, mostrar «desconhecido». Não comparar taxa por usuários Play com taxa por sessões RUM nem completar lacunas de uma com a outra.

## Do relato à decisão

1. **Conferir a build antes de resolver frames.** Android JVM: `mapping.txt` do R8 daquela variante/release. NDK: ELF com símbolos da biblioteca e ABI certas, com GNU build ID correspondente. iOS: dSYM por imagem (app ou framework), UUID igual ao do binário distribuído. Versão comercial igual não basta.[19][18][11] Proposta: arquivar no CI de release com acesso restrito; se faltar o artefato ou o identificador divergir, manter «sem símbolos» e indicar qual pedir. Não usar a build vizinha nem incluir símbolos no evento.
2. **Separar repetição de retransmissão.** Proposta: deduplicar por fonte + app + ID de evento. Agrupar por plataforma, classe/motivo, módulo e primeiro frame útil sanitizado, preservando a issue original. Build é dimensão de regressão, não prova de que dois eventos são iguais. Reagrupar de forma reversível depois da simbolicação. Se não houver ID comum entre provedores, sinalizar associação provável e não somar os totais.
3. **Correlacionar sem identificar pessoas.** Se necessário, aceitar um ID aleatório efêmero por operação e apenas nomes de rota predefinidos. Vincular erro e recurso da mesma sessão autorizada; proximidade temporal isolada não prova causalidade. Sem ID compatível, manter os relatos separados. Nunca correlacionar por e-mail, conta, IP ou ID de publicidade.

### Uma lista e um detalhe, não sete dashboards

**Lista proposta:** fixar app e plataforma; filtros principais de versão, build e SO, depois período, ambiente e fonte. Priorizar regressão na release atual com impacto observado, acima de fatal antigo isolado. Mostrar tipo, afetados ou ocorrências (com unidade), taxa só com denominador compatível, tendência e atualização. Amostra pequena ganha aviso, não pontuação alta por uma variação percentual isolada.

**Detalhe sob demanda:** responder «o que foi observado?», «o que falta?» e «qual o próximo passo?». Mostrar origem, confiança (confirmado / indício), primeira e última build afetada, frames permitidos e estado dos símbolos. Exemplo fictício: **“Travamento no início · iOS · indício do SDK. Falta o motivo de término do sistema. Próximo passo: conferir o relatório da mesma build em um dispositivo de QA.”** Não exibir stack bruta, abrir tela de fornecedor sem permissão nem sugerir correção automática sem evidência.

### Contrato de privacidade proposto

- Lista permitida antes da persistência ou saída: fonte, classe fechada, plataforma, versão/build, SO, ABI, módulo/frame aprovado, janela temporal e contadores. Sanitizar no dispositivo de origem, inclusive atributos automáticos e erros aninhados; campo desconhecido é rejeitado. Se o SDK não permitir cumprir essa política, não habilitar sua coleta.
- Não devem sair do dispositivo pelo fluxo: logcat integral, `.ips`/tombstone bruto, dumps de memória, stdout, texto livre, caminhos locais, telas, replay, conteúdo digitado, URLs completas/query strings, headers, cookies, tokens, corpos HTTP, localização precisa ou identificadores de pessoa/dispositivo. Hash de PII não a torna aceitável. Para fontes já instrumentadas, restringir a leitura na origem a uma projeção sanitizada; sem projeção segura, manter importação manual.
- RBAC por app, ambiente e finalidade: analista lê resumos; responsável por release gere mapas/símbolos; administrador concede e revoga conectores. SDK só com identificador/token de **ingestão** previsto para cliente. Credenciais de consulta, chaves privadas Apple e segredos de serviço ficam no cofre do conector em backend autorizado (ou chaveiro local para OAuth individual). Nunca no app distribuído, frontend, Markdown, Git ou logs. Limitar escopo e retenção, registrar acesso sem payload, revogar e expirar caches; compartilhar o resumo exige prévia e decisão separadas.

## MVP e validação futura

**Primeira entrega proposta:** somente importação manual, local e sem rede de resumos Android/iOS com esquema fechado; lista filtrável, detalhe, estado de simbolicação e indicação de evidência ausente. Sem scraping, instalação automática de SDK, upload ou busca em dispositivo alheio. **Segunda entrega:** pilotar um único leitor autorizado escolhido pela pergunta da equipe, somente após validar escopo, amostra, atraso, orçamento e revogação. Não exigir conta para o MVP.

| Caso inteiramente sintético, ainda não executado | Critério de aceite futuro |
|---|---|
| Duas releases Android com a mesma versão visível, mappings diferentes; biblioteca NDK de outra ABI | Resolver apenas a combinação exata; identificar o mapping ou build ID que falta. |
| Um ANR recuperado com trace antigo, seguido de término por sinal; um erro HTTP tratado | Não promover trace antigo a causa da morte, não chamar o sinal de OOM e não contar HTTP tratado como fatal. |
| iOS: hang recuperado, watchdog inferido e jetsam documentado; dSYM de UUID divergente | Três diagnósticos distintos; só o artefato do SO confirma a razão. Não inventar stack para jetsam nem simbolicar com UUID errado. |
| Evento reenviado, grupo com ocorrências distintas e taxa Play em janela ainda incompleta | Remover apenas a retransmissão; contar ocorrências válidas e adiar comparação da taxa até a janela fechar. |
| Importação sem build; provedor revogado; sessão amostrada sem recurso retido | Exibir respectivamente «build ausente», «sem acesso» e «contexto indisponível», nunca taxa zero ou atribuição de culpa à rede. |
| Marcadores fictícios de e-mail, token e URL aninhados; tentativa de leitura de outro projeto | Rejeitar dados fora do esquema antes de salvar; negar consulta cruzada sem expor o conteúdo. |

[Voltar ao dossiê](README.md) · [Guia das fontes](fontes.md#fontes-mobile)

## Sources

[1] https://developer.android.com/studio/debug/logcat.md.txt — Logcat em QA
[2] https://developer.android.com/reference/android/app/ApplicationExitInfo?hl=en — Motivos e traces de saída
[3] https://developer.android.com/reference/android/app/ActivityManager?hl=en — Histórico de saída por pacote
[4] https://developer.android.com/google/play/vitals.md.txt — Android vitals: população
[5] https://developers.google.com/play/developer/reporting/reference/rest — Play: Reporting API
[6] https://developers.google.com/play/developer/reporting/metricset-intro — Play: taxas e atualização
[7] https://developers.google.com/play/developer/reporting/reference/rest/v1beta1/vitals.errors.reports/search — Play: filtros de relatos
[8] https://developer.android.com/google/play/vitals/lmk.md.txt — Play: low memory killers
[9] https://developer.apple.com/documentation/xcode/acquiring-crash-reports-and-diagnostic-logs.md — Apple: obtenção de relatórios
[10] https://developer.apple.com/documentation/xcode/identifying-high-memory-use-with-jetsam-event-reports.md — Apple: jetsam
[11] https://developer.apple.com/documentation/xcode/adding-identifiable-symbol-names-to-a-crash-report.md — Apple: simbolicação
[12] https://developer.apple.com/documentation/metrickit.md — Apple: MetricKit
[13] https://developer.apple.com/documentation/appstoreconnectapi/power-and-performance-metrics-and-logs.md — Apple: métricas e assinaturas
[14] https://developer.apple.com/documentation/appstoreconnectapi/retrieve-power-and-performance-metrics-and-log-insights.md — Apple: disponibilidade dos diagnósticos
[15] https://developer.apple.com/documentation/xcode/analyzing-responsiveness-issues-in-your-shipping-app.md — Apple: responsividade
[16] https://firebase.google.com/docs/crashlytics/android/customize-crash-reports.md — Crashlytics: Android
[17] https://firebase.google.com/docs/crashlytics/ios/customize-crash-reports.md — Crashlytics: iOS
[18] https://firebase.google.com/docs/crashlytics/ndk-reports.md — Crashlytics: NDK
[19] https://firebase.google.com/docs/crashlytics/android/get-deobfuscated-reports.md — Crashlytics: Android ofuscado
[20] https://firebase.google.com/docs/crashlytics/troubleshooting.md?platform=android — Crashlytics: ANR e cobertura
[21] https://firebase.google.com/docs/reference/crashlytics/rest — Crashlytics: leitura REST
[22] https://firebase.google.com/docs/reference/crashlytics/rest/v1alpha/projects.apps.events/list — Crashlytics: eventos e janela
[23] https://firebase.google.com/docs/crashlytics/bigquery-export.md — Crashlytics: exportação BigQuery
[24] https://docs.datadoghq.com/error_tracking/frontend/mobile/android.md — Datadog: erros Android
[25] https://docs.datadoghq.com/error_tracking/frontend/mobile/ios.md — Datadog: erros iOS
[26] https://docs.datadoghq.com/real_user_monitoring/application_monitoring/kotlin_multiplatform/setup.md — Datadog: SDK KMP
[27] https://docs.datadoghq.com/api/latest/rum/search-rum-events.md — Datadog: eventos RUM
[28] https://docs.datadoghq.com/api/latest/error-tracking/search-error-tracking-issues.md — Datadog: issues
[29] https://docs.datadoghq.com/real_user_monitoring/guide/mobile-sdk-upgrade.md — Datadog: instrumentação mobile
[30] https://docs.sentry.io/platforms/android — Sentry: Android
[31] https://docs.sentry.io/platforms/apple/guides/ios — Sentry: iOS
[32] https://docs.sentry.io/api/events/list-an-issues-events.md — Sentry: consulta por issue
[33] https://opentelemetry.io/docs/platforms/client-apps/android — OpenTelemetry: Android
[34] https://opentelemetry.io/docs/languages/swift — OpenTelemetry: Swift
[35] https://developer.apple.com/documentation/xcode/interpreting-the-json-format-of-a-crash-report.md — Apple: JSON .ips
[36] https://developer.apple.com/documentation/xcode/addressing-watchdog-terminations.md — Apple: watchdog
[37] https://docs.datadoghq.com/real_user_monitoring/android/data_collected.md — Datadog: dados Android
[38] https://docs.datadoghq.com/real_user_monitoring/ios/data_collected.md — Datadog: dados iOS
[39] https://docs.sentry.io/platforms/android/configuration/using-ndk — Sentry: NDK
[40] https://developer.apple.com/documentation/metrickit/mxforegroundexitdata.md — MetricKit: contadores de saída
[41] https://developer.apple.com/documentation/appstoreconnectapi/beta-feedback-crash-submissions.md — App Store Connect: feedback beta
[42] https://docs.datadoghq.com/data_security/real_user_monitoring.md — Datadog: retenção RUM
[43] https://firebase.google.com/docs/reference/crashlytics/rest/v1alpha/projects.apps.reports/get — Crashlytics: relatórios calculados
[44] https://docs.sentry.io/platforms/android/configuration/app-not-respond.md — Sentry: ANR
[45] https://docs.sentry.io/platforms/apple/guides/ios/configuration/watchdog-terminations.md — Sentry: watchdog
[46] https://docs.datadoghq.com/real_user_monitoring/application_monitoring/android/advanced_configuration.md — Datadog: erros tratados Android
[47] https://docs.datadoghq.com/real_user_monitoring/application_monitoring/ios/advanced_configuration.md — Datadog: erros tratados iOS
