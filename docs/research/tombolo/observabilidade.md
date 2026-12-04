# Observabilidade: o que sabemos quando um processo desaparece?

Um worker pode gravar o resultado e cair antes de responder. Também pode sair com código zero sem gravar nada. No contrato proposto para o Tombolo, o supervisor atesta a saída do processo; o recibo durável da operação atesta o resultado. Na falta de recibo, mostrar «resultado desconhecido», não «falhou, tente outra vez».

## Quem consegue observar o quê

Matriz de **instrumentação proposta**, não de suporte certificado. O sensor indicado é quem tem condições de testemunhar o evento. «Sem observador» é um resultado válido. Em POSIX, APIs como `subprocess` distinguem retorno normal de sinal; em Windows, o status pode conter o valor de uma exceção não tratada. Não interpretar o mesmo inteiro do mesmo jeito nos três sistemas. [D13](fontes.md#d13) · [D14](fontes.md#d14)

| SO e superfície | Crash nativo | Exceção JS | Saída / sinal | OOM / kill | Hang / timeout | Falha recuperável |
|---|---|---|---|---|---|---|
| macOS · CLI | Relatório compatível com o binário; CLI efêmera pode não voltar | Só se hospeda JS; tratar na fronteira | Chamador guarda status e sinal separadamente | Sem evidência do SO, causa desconhecida | Chamador com prazo; CLI solta sem testemunha | Código estável + orientação no terminal |
| Windows · CLI | Captura de exceção nativa em binário instrumentado | Idem, só no runtime JS | Pai espera o término e lê status Win32 | Encerramento forçado não identifica OOM | Prazo no chamador, inclusive se a saída de texto continua | Categoria estável; nunca analisar texto localizado |
| Linux · CLI | Repórter de sinal fatal se instalado no binário | Só se houver JS | Pai lê saída ou sinal, não deduz causa pelo código do shell | SIGKILL isolado não prova OOM | Prazo externo, não timer no processo travado | Retorno tipado e ação local |
| macOS · supervisor / worker | Repórter em cada binário; pai sobrevive ao filho | Adaptador só no filho JS | Pai registra o fim do filho; se o pai sumir, reconciliar na retomada | Sem evidência atribuível, «interrompido» | Heartbeat do worker + prazo monotônico do pai | Erro de tarefa por IPC; worker pode continuar |
| Windows · supervisor / worker | Captura no filho; status e recibo independentes | Adaptador no filho JS | Espera pelo handle do processo; não converter status em sinal POSIX | Distinguir ordem de parada emitida pelo pai de causa desconhecida | Vigia externo; parar a árvore sob controle do supervisor | Classificar resposta do worker antes de decidir retry |
| Linux · supervisor / worker | Handler no filho; pai registra o desaparecimento | Adaptador no filho JS | Status observado pelo pai, inclusive sem resposta IPC | `memory.events`/`oom_kill` é contador de grupo; só atribuir com isolamento e correlação [D15](fontes.md#d15) | Pulso ausente é suspeita; guardar prazo e decisão do vigia | Falha transitória não precisa reiniciar o worker |
| macOS · desktop | App Apple: crash + dSYM; host e helper são distintos | Renderer Electron ou WKWebView no Tauri | Supervisor ou reconciliação no próximo início | Razão de perda do renderer quando disponível; não vale para o app inteiro | Pulso do loop da UI observado fora da UI | Mensagem local; trabalho pode sobreviver à janela |
| Windows · desktop | Exceção no host nativo; preservar vínculo com PDB | Renderer Electron ou WebView2 no Tauri | Observar separadamente host, UI e sidecar | Usar razão explícita; não converter saída anormal em OOM | Vigiar resposta da UI sem confundir com trabalho lento | Permitir reabrir a janela sem reenfileirar a tarefa |
| Linux · desktop | Sinal no host nativo + símbolos do ELF correto | Renderer Electron ou WebKitGTK no Tauri | Registrar qual processo caiu, não só a janela | Motivo do renderer ou evidência isolada do SO | Separar UI travada, worker vivo e host suspenso | Erro de operação não equivale a crash do host |

**Distinções por runtime.** Electron distingue, por exemplo, `crashed`, `killed`, `oom` e `memory-eviction` no término do renderer; o último é prevenção, não OOM consumado. Tauri usa um core Rust e webviews do SO; o diagrama oficial mostra troca de eventos/comandos com cada webview. Um erro JS não diagnostica a morte do core nem de um sidecar. [D7](fontes.md#d7) · [D8](fontes.md#d8)

Em Compose Desktop/JVM, distinguir exceção de tarefa, exceção não tratada de thread, `OutOfMemoryError` da VM e falha nativa de VM/JNI. Proposta nos três SOs: capturar categoria na fronteira da tarefa, observar saída da VM pelo pai e, só sob diagnóstico separado, cruzar módulo JNI e símbolos nativos. O relatório fatal do HotSpot pode conter argumentos e variáveis de ambiente: não anexar. KMP é uma estrutura de projeto, não um único runtime de crash; separar adaptador JVM, Kotlin/Native e Apple conforme o binário efetivamente distribuído. [D11](fontes.md#d11) · [D24](fontes.md#d24)

## Escolha do instrumento

| Opção | Cobertura documentada e uso plausível | Onde parar |
|---|---|---|
| Datadog | Em C/C++, sinais fatais não tratados no macOS/Linux e exceções estruturadas no Windows; o relatório local segue no próximo lançamento. Electron 39+ nos três SOs: SDK no main para erros não tratados/crashes; Browser SDK no renderer para JS. Agrupamento no Error Tracking. [D17](fontes.md#d17) · [D18](fontes.md#d18) · [D26](fontes.md#d26) | CLI de uso único pode nunca reenviar. O guia Electron avisa que há caminhos locais não reescritos e eventos de crash nativo que o filtro não descarta. O SDK KMP citado cobre Android/iOS, não Compose Desktop. Não iniciar captura automática se ela não puder respeitar a política. [D18](fontes.md#d18) · [D20](fontes.md#d20) · [D19](fontes.md#d19) |
| Firebase Crashlytics | Para app Apple, o guia trata macOS explicitamente e explica o upload de dSYM. Há também guia web para **erros**, em preview, com plano Blaze. [D16](fontes.md#d16) · [D25](fontes.md#d25) | Isso não certifica CLI macOS, worker separado, JVM desktop, host Tauri nem Electron completo. Na lista funcional do SDK Firebase C++ desktop, Crashlytics não aparece; é um fluxo beta de desenvolvimento, não uma promessa de crash nativo Windows/Linux. [D4](fontes.md#d4) |
| OpenTelemetry | Instrumentação para operações conhecidas; SDK Java emite métricas, logs e traces. Propagação relaciona processos; Collector recebe, processa e exporta. Fila persistente é configurável; fila cheia ou retry esgotado pode perder dados. [D5](fontes.md#d5) · [D21](fontes.md#d21) · [D9](fontes.md#d9) | Não é repórter universal de crashes, simbolicador nem painel. Um processo morto não finaliza seu próprio span com garantia. Proposta: eventos mínimos do supervisor primeiro; exportação OTLP opcional depois. |
| Sentry | O projeto Native lista backend Crashpad em macOS, Windows e Linux. Há SDK específico para Electron (main e renderers) e SDK Java aplicável a Kotlin/JVM. O serviço documenta dSYM, PE/PDB e ELF para simbolicação. [D6](fontes.md#d6) · [D27](fontes.md#d27) · [D24](fontes.md#d24) · [D22](fontes.md#d22) | Minidump pode conter memória; não vai no canal padrão. Java não garante captura de crash JNI. Estes guias não certificam integração ponta a ponta de Tauri ou distribuição Kotlin/Native; validar host, sidecar e motor web separadamente. |

**Decisão proposta:** para investigar «o worker desta versão parou de confirmar resultados», basta o journal local com resultados e tempos. Só pilotar um repórter nativo quando a pergunta passar a ser «qual módulo desta build caiu?» e os símbolos e o consentimento estiverem resolvidos. Escolher um dono da captura nativa por processo.

## Do evento à investigação: caminho proposto

```text
CLI / worker / host / renderer → classificador local → histórico da execução
supervisor → estado do filho ──────────────────────┘             │
                                       consentimento + lista permitida
                                                                ↓
                              fila limitada → lote → dedup por ID → painel
CI de release → cofre restrito de símbolos → diagnóstico separado e autorizado
```

- **Correlação.** Ao admitir a ocorrência, criar `run_id` aleatório e efêmero; cada tentativa ganha `attempt_id`. Passar IDs ao filho por IPC tipado. Pai e filho relatam observações diferentes da mesma tentativa: não somá-las como dois crashes. Só o supervisor reconciliado marca o estado terminal; um worker que cai depois do commit não invalida o recibo. Se o supervisor cair, no próximo início verificar recibos e posse antes de classificar os registros abertos.
- **Lista permitida antes de gravar ou exportar.** Versão e build de distribuição, família do SO, arquitetura, papel do processo, fase, classe de erro fechada, tipo de término, duração em faixa e IDs aleatórios por execução/evento. Bloquear campos desconhecidos, texto livre e atributos automáticos do SDK. Não incluir prompts, argumentos, código, caminhos, URLs de trabalho, nomes, PII, chaves, stdout/stderr, dumps ou stacks brutas. Hash de um caminho não o torna um identificador aceitável. Sem identificador permanente de pessoa ou máquina. Evitar logs de IP no ingresso; se a coleta não puder cumprir a política anunciada, manter a exportação desligada.
- **Offline e retirada de consentimento.** Histórico operacional local não é a fila de exportação. Esta só recebe eventos permitidos após opt-in; usar armazenamento protegido, limite por idade e bytes e descarte contabilizado. Remover só depois de confirmação do lote; reconectar com backoff e aleatoriedade. O servidor insere por `event_id` único: se a confirmação se perder, o mesmo evento não altera a contagem. Revogação interrompe envio e apaga pendências, sem transformar o histórico anterior em lote retroativo. A CLI não espera rede para sair.
- **Simbolicação fora do canal padrão.** CI arquiva símbolos do binário exato: UUID/dSYM no macOS, identificação do PDB correspondente no Windows, build ID e debug ELF no Linux; bundles JS e mapas separados por build e processo. Manter mapas com fonte incorporada e símbolos em cofre de acesso restrito, nunca em evento. [D22](fontes.md#d22) · [D18](fontes.md#d18) Proposta: resolver localmente ou em ambiente restrito, descartar caminhos e retornar só módulo permitido e categoria. Se faltar correspondência, marcar «sem símbolos», não usar os da versão mais próxima. Se o SDK só funcionar enviando memória bruta, não ativá-lo no fluxo padrão. Diagnóstico assistido requer política distinta, prévia legível, destino, prazo de exclusão e autorização específica; opt-in não libera anexos brutos automaticamente.
- **Duas chaves, dois problemas.** `event_id` elimina retransmissões. Uma assinatura de problema agrupa eventos legítimos por família de erro, papel e local lógico predefinido; se houver símbolo autorizado, usar identificador de frame sanitizado. Manter versão como dimensão para detectar regressão sem fragmentar a mesma família. Nunca deduplicar duas execuções distintas só porque caíram no mesmo ponto.

### Duas interfaces, não dois painéis iguais

| Pergunta de operação | Visão mínima e decisão |
|---|---|
| Piorou após a atualização? | Comparar resultados por build, SO e papel, com denominador de tentativas observadas no mesmo grupo. Exibir volume, cobertura opt-in e perdas da fila; ausência de eventos não significa zero falhas. |
| Quem caiu primeiro? | Abrir um `run_id`: planejado, admitido, início do worker, último progresso, sinal/status observado, recibo e aviso. Distinguir instante observado de ordem causal; filtrar tentativas da mesma execução. |
| É falha recorrente ou reenvio? | Agrupar por assinatura; contar eventos distintos, tentativas e execuções afetadas separadamente. Mostrar primeira/última build afetada e quantas ocorrências ficaram sem símbolos. |
| O sistema está travado ou sem executor? | Separar atraso antes de adquirir trabalho de duração depois de adquirido, heartbeat do supervisor de progresso útil do worker, e pendência de aprovação de timeout. Medir idade do item mais antigo e perdas por quota. |

**Para a pessoa**, a mensagem deve dizer o que aconteceu, o que se sabe sobre o efeito e qual ação é segura. Exemplo: «O executor foi interrompido antes de confirmar o envio. Confira o destino antes de tentar de novo.» Ações: **Ver execução** e **Conferir resultado**. Mostrar **Tentar novamente** apenas quando o efeito não ocorreu ou é idempotente. Em «Detalhes», mostrar versão, etapa, categoria, estado do recibo e referência curta; «Copiar diagnóstico» abre prévia sanitizada. Copiar, enviar e permitir coleta futura são decisões separadas. Falhar no envio do diagnóstico não invalida o resultado do trabalho.

### Orçamento e avisos antes de ativar

Projetar a partir de medições de um piloto sintético: execuções × tentativas × eventos por tentativa × tamanho sanitizado; acrescentar índices, retenção, armazenamento de símbolos e saída de rede. Calcular o cenário normal **e** uma margem explícita para tempestade de retries ou regressão de release; não há taxa ou preço medido neste estudo. Acordar teto por período e reserva antes do piloto; avisar o responsável ao entrar na reserva, limitar anexos e amostragem de sucessos antes do teto e suspender exportação ao atingi-lo. Manter contadores locais de perda. Não usar IDs por run como rótulos de métricas de alta cardinalidade. A cobrança do fornecedor de diagnóstico e o orçamento de inferência dos bots são controles distintos.

### Critérios de aceite propostos, não executados

Usar destinos em memória, relógio controlado e marcadores fictícios. Repetir por SO, arquitetura e runtime que se pretenda anunciar; falta de bancada é «não validado», não aprovação por analogia.

| Injeção sintética | O que verificar |
|---|---|
| Simular término nativo, exceção JS e erro recuperável em processos distintos | A matriz identifica a testemunha correta. Erro tratado não vira crash, renderer perdido não encerra artificialmente o worker. |
| Simular saída zero sem recibo, saída não zero, kill externo e marca inequívoca de OOM | Status e causa permanecem separados. Sem evidência atribuível, causa desconhecida; sem recibo, resultado não confirmado. |
| Parar o heartbeat; congelar apenas a UI; simular suspensão do host | Tempo excedido não é rotulado como crash; a retomada não cria execução duplicada. |
| Derrubar o supervisor antes/depois do recibo e reiniciar | No primeiro caso há reconciliação; no segundo o resultado durável prevalece. |
| Simular rede ausente, confirmação perdida, disco cheio e retirada de opt-in | A tarefa termina localmente; reenvio não duplica evento; limite gera contador de perda; revogação elimina pendências. |
| Inserir marcadores fictícios de prompt, argumento, caminho, segredo, e-mail e código em erro aninhado | Nenhum marcador aparece no journal diagnóstico, na fila, na prévia ou no lote serializado; campo fora da lista é rejeitado mesmo em caso de erro do filtro. |
| Usar símbolo de outra build e multiplicar falhas além da reserva | Evento fica sem simbolicação; aviso de orçamento aparece antes do bloqueio. Nenhum envio real é necessário para aceitar o teste. |

[Voltar à síntese](README.md) · [Contrato de uma ocorrência agendada](bots-agendamento.md)
