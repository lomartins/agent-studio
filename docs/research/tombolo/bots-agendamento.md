# Bots: o que significa prometer uma execução às 8h?

A primeira escolha não é a expressão de calendário. É dizer onde o trabalho vai acontecer. Uma agenda pode vencer com o notebook fechado; um executor que precisa dos arquivos desse notebook não pode lê-los enquanto ele está desligado.

## O que cada produto documenta

As linhas abaixo descrevem interfaces públicas, não ensaios com contas. **Agenda** determina quando o trabalho passa a ser devido. **Executor** precisa estar disponível, ter os dados necessários e ter permissão para agir.

| Superfície | O que a pessoa controla e recebe | Limite da evidência |
|---|---|---|
| Grok consumidor | Automations no site e nos apps permite escolher horário no próprio fuso, recorrência ou disparo por e-mail. Há execução manual, pausa, edição e exclusão. Cada execução abre uma conversa no histórico; o aviso pode ser por e-mail, app, ambos ou nenhum. [P1](fontes.md#p1) | A tela ilustra o compromisso com a pessoa. Não especifica a fila, o comportamento no horário de verão nem uma garantia de entrega. |
| xAI para desenvolvedores | Na API de Chat Completions, `deferred` devolve um identificador para buscar **uma resposta** depois. No Agent SDK, *schedule* é definido no deploy em cron UTC; *reminder* é criado em tempo de execução e acorda uma conversa. [P2](fontes.md#p2) · [P8](fontes.md#p8) | Uma resposta assíncrona não é uma agenda recorrente. Nem a API de inferência nem o runtime do SDK descrevem o backend do Grok consumidor. |
| ChatGPT Tasks | Criar pela conversa ou por Scheduled, escolher tarefa única ou recorrente, revisar, pausar ou excluir; push e e-mail são configuráveis. Uma tarefa criada em um projeto não ganha acesso aos arquivos que foram enviados ao projeto. Uma execução pode consumir a franquia mesmo sem postar atualização. [P3](fontes.md#p3) | Silêncio não é prova de que não rodou. A documentação distingue tarefas que só rodam no computador; não assumir execução remota para qualquer tarefa chamada *Scheduled*. |
| Codex Automations | O endereço do Codex hoje encaminha para Scheduled tasks. Um projeto local pode rodar no diretório ou em worktree isolada: computador ligado, app em execução, permissões padrão da sandbox. A caixa Scheduled sinaliza resultados para revisão. Em contraste, a documentação de Codex Cloud diz que o trabalho na nuvem continua com o computador suspenso. [P4](fontes.md#p4) · [P7](fontes.md#p7) | Worktree isola mudanças; não mantém o notebook acordado. Execução em nuvem não implica acesso aos arquivos locais nem migração automática de uma automação que perdeu o horário. |

**Nomes parecidos, produtos diferentes.** Aqui, OpenBot é o workspace de agentes da Nightly Labs: cada agente mantém workspace e histórico; o próprio projeto identifica sua licença como PolyForm Noncommercial. Não o contamos como OSS permissivo. OpenBots Studio, no plural, se identifica no README histórico como ambiente de desenvolvimento para a plataforma de RPA OpenBots. Essa referência identifica o projeto; não demonstra suporte, licenciamento comercial ou operação atual de seu servidor. [P5](fontes.md#p5) · [R1](fontes.md#r1)

## O que o código aberto permite conferir

**Experiência documentada:** no Hermes, criar, pausar e editar a regra pode começar em linguagem natural; a execução agendada não pode criar outra agenda recursivamente. No OpenClaw, o agendador persiste as regras, acorda o agente e permite entregar o resultado a um canal, webhook ou a lugar nenhum; há consulta de histórico. Para o Tombolo, a distinção útil é entre criar a regra, inspecionar uma execução e escolher seu destino. [H3](fontes.md#h3) · [C3](fontes.md#c3)

| Projeto e revisão | Decisão visível no código | O que não demonstra |
|---|---|---|
| Hermes Agent, `d98a2edff3094c7cd15f2378029601ee2bebda15` | Em `cron/missed_runs.py:88–115`, depois da tolerância, o scanner persiste a próxima data e registra as ocorrências perdidas; pode pular ou condensar o atraso em uma execução. A função conta até um teto, não infinitamente. Em `cron/occurrences.py:9–54`, horários com fuso são normalizados em UTC; a consulta de conclusão usa tarefa + instante. [H1](fontes.md#h1) · [H2](fontes.md#h2) | Encontrar um recibo evita repetir aquela ocorrência; não prova que um destino externo nunca recebeu o mesmo efeito duas vezes. |
| OpenClaw, `79fe1337a5b6e8eb2860ecb3fb67b645cea30ed2` | Em `src/cron/service/timer-runnable.ts:26–76`, a comparação leva em conta o fim de execuções concluídas/puladas e a ativação da regra editada. O teste de admissibilidade rejeita uma execução já ativa antes mesmo de aceitar o modo forçado; no caminho normal respeita a espera após erro (`:85–105`, `:141–146`). [C2](fontes.md#c2) | É uma decisão de elegibilidade nessa revisão, não uma garantia de exclusão mútua entre máquinas nem de sucesso do worker. |

**Inferência.** Mostrar só «próxima execução amanhã» esconde duas situações que exigem decisões diferentes: a execução de hoje foi descartada ou foi condensada em outra. O histórico deve distingui-las, mesmo quando não há resultado nem notificação. Como contraponto, o próprio Kubernetes descreve criação aproximada de Jobs, com possibilidade de duplicata ou ausência, e recomenda idempotência. [P9](fontes.md#p9)

## Por que não prometer «exatamente uma vez»

Andrew D. Birrell e Bruce Jay Nelson (1984), *Implementing Remote Procedure Calls*, DOI 10.1145/2080.357392, §3.1–3.2: no protocolo estudado, depois de certa classe de erro o chamador não sabe se o procedimento executou. O identificador da chamada serve para associar respostas e reconhecer retransmissões. [A4](fontes.md#a4)

J. H. Saltzer, D. P. Reed e D. D. Clark (1984), *End-to-End Arguments in System Design*, DOI 10.1145/357401.357402, seções sobre confirmações e supressão de duplicatas: a confirmação do transporte não basta para atestar o resultado que interessa à aplicação. [A3](fontes.md#a3) **Aplicação ao Tombolo:** contar um efeito confirmado pelo destino, não tentativas nem respostas da fila. Nenhum dos artigos descreve a implementação dos produtos fechados acima.

## Contrato proposto para o Tombolo

Separar a regra de agenda, a ocorrência prevista, a tentativa de execução e a entrega do aviso. O histórico deve responder a quatro perguntas diferentes: era para rodar? Começou? O efeito foi confirmado? Alguém foi avisado?

```text
regra versionada + fuso → agenda → ocorrência durável → fila de elegíveis
                                                       ↓
histórico ← recibo do efeito ← executor ← autorização + reserva de custo
    ↓
caixa de avisos → notificação opcional (não dispara nova execução)
```

1. **Na criação**, mostrar «neste computador» ou «em executor remoto», próximos horários com fuso, política de atraso, recursos exigidos e limite de gasto. Local é o padrão; remoto é opção futura explícita, nunca substituto automático para um laptop ausente. Rodar agora cria ocorrência manual distinta. Prévia não executa ferramentas.
2. **Tempo civil.** Guardar regra, zona IANA e revisão, não apenas um deslocamento UTC. Materializar cada ocorrência com instante UTC e horário civil original. Para horário inexistente no avanço do relógio, pular e explicar; para horário repetido, executar só na primeira ocorrência. Mostrar ambas as decisões na prévia. Mudar o fuso do sistema não altera uma agenda fixada; editar a agenda vale só dali em diante. Intervalos de duração não devem ser reinterpretados como «mesma hora amanhã».
3. **Desligamento e retorno.** No reinício, comparar último cursor persistido e relógio atual. No mesmo commit local, inserir a ocorrência com chave única `(regra, revisão, instante)` e avançar o cursor. Para resumo recorrente, condensar atrasadas em uma dentro da janela de frescor; para alerta vencido, expirar. Não reproduzir uma semana de tarefas por padrão. Mostrar quantas foram puladas ou, se a contagem foi limitada, um limite inferior. Falta de executor não é falha do modelo.
4. **Disputa.** Adquirir a ocorrência atomicamente, com concessão temporária (*lease*) e geração crescente. Só o detentor atual pode confirmar a transição; impor uma execução por recurso mutável e teto global. Se houver sobreposição, deixar a próxima em espera ou condensá-la conforme a regra. A expiração da concessão permite investigar o dono anterior, não autoriza automaticamente um segundo efeito.
5. **Aprovação e cancelamento.** Leitura permitida pode prosseguir. Escrita, envio ou gasto fora da autorização reservada aguardam decisão com destino, escopo, custo máximo e validade. Vincular a decisão à ocorrência e à versão da ação; mudança invalida a aprovação. Pausar só impede ocorrências futuras. Cancelar a atual pede parada cooperativa, revoga a concessão e, passado o prazo, o supervisor encerra a árvore. Registrar «efeito já confirmado» ou «efeito desconhecido»; cancelamento não desfaz escrita.
6. **Repetição e entrega.** Cada tentativa tem novo ID, mas reutiliza a chave do efeito no destino. Em erro transitório antes do efeito, espera exponencial com aleatoriedade, prazo, limite de tentativas e orçamento. Após confirmação perdida, consultar o recibo no destino; sem recibo ou idempotência do destino, parar para reconciliação humana. Resultado e intenção de avisar entram na mesma transação; reentregar o aviso por chave própria. Sem permissão para push, o resultado continua na caixa local.

### Critérios de aceite propostos, não executados

| Ensaio com relógio, executor e destino falsos | Resultado exigido |
|---|---|
| Adiantar e atrasar o relógio numa zona com DST; repetir o mesmo tick e mudar a zona do sistema | A prévia e o histórico concordam; nenhum efeito no intervalo inexistente, só um no repetido; a regra mantém sua zona. |
| Suspender por várias janelas; reiniciar duas vezes; editar a regra entre retomadas | Só uma recuperação dentro da janela, lacuna visível, nenhum horário retrospectivo criado pela edição. |
| Dois workers disputam a ocorrência; o antigo volta depois de perder a concessão | Um único dono confirma; resposta antiga não altera o estado. Sem destino idempotente, caso ambíguo não é reexecutado. |
| Destino aplica o efeito, resposta se perde; depois só o canal de aviso falha | Reconciliar o recibo sem repetir o efeito. Reenviar o aviso não muda tentativas de execução. |
| Cancelar enquanto aguarda aprovação e durante escrita; tentar reutilizar aprovação expirada | Nenhum novo efeito autorizado; histórico separa parada confirmada, efeito anterior e incerteza. |
| Estimar gasto acima do teto, inclusive nas tentativas restantes | Não iniciar a próxima tentativa; oferecer reduzir escopo, reagendar ou aprovar novo limite. |

[Voltar à síntese](README.md) · [Como investigar uma execução interrompida](observabilidade.md)
