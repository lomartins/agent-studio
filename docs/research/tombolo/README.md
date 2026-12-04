# Tombolo: bots agendados e diagnóstico de falhas

**Recomendação:** começar com um executor local que registra o que aconteceu e sabe quando não deve tentar de novo. Adiar executor remoto e telemetria externa. O primeiro critério de qualidade não é receber um push às 8h; é conseguir explicar, ao reabrir o computador às 10h, se a tarefa rodou, foi pulada ou ainda exige uma decisão.

## O que muda a decisão

- **Agendar não garante executar.** Grok documenta uma conversa por execução e avisos opcionais. ChatGPT Tasks permite gerenciar tarefas sem que toda execução publique uma atualização. No Codex, trabalho agendado que depende de arquivos locais requer computador ligado e app aberto. Exibir o local de execução antes de salvar a regra. [Comparação e fontes](bots-agendamento.md)
- **Retomar não é repetir tudo.** Hermes e OpenClaw têm decisões explícitas em código para ocorrências perdidas. No Tombolo, um resumo ainda útil pode condensar atrasos; um lembrete vencido deve expirar com explicação. Se um envio pode ter ocorrido, conferir o destino antes de repetir. [Código e contrato de recuperação](bots-agendamento.md#o-que-o-código-aberto-permite-conferir)
- **Processo encerrado não é resultado confirmado.** O pai observa a saída do worker; só um recibo da operação confirma o efeito. Se caiu o renderer, pode bastar reabrir a janela. O painel de engenharia precisa da sequência causal; a pessoa precisa saber o próximo passo seguro. [Matriz por SO e processo](observabilidade.md)

## Sequência de adoção proposta

| Etapa | Entrega mínima | Condição para avançar |
|---|---|---|
| 1. Execução local manual | Identidade da execução, recibo, histórico e mensagem acionável; rede dispensável para diagnóstico | Fechar a UI não repete trabalho; saída sem recibo não aparece como sucesso. |
| 2. Agenda local | Fuso, prévia, política de atraso, limite de concorrência e orçamento | Simular suspensão, mudança de horário e dois workers sem efeito duplicado. |
| 3. Ações com efeito | Aprovação com prazo e escopo, cancelamento, reconciliação e aviso separado | Perder a confirmação de envio não causa um segundo envio; cancelar não promete desfazer. |
| 4. Diagnóstico opcional | Eventos sanitizados, fila limitada e diagnóstico por build/processo | Inspecionar lote sintético e retirada de consentimento. Só então avaliar um repórter por runtime. |
| 5. Executor remoto, se necessário | Permissões e dados explicitamente distintos dos do laptop | Demonstrar a retomada com indisponibilidade de cada lado, custo limitado e acesso revogável. |

**Como ler:** «documentado» descreve uma superfície pública; «código» identifica uma revisão e linhas; «inferência» interpreta a evidência; «proposta» e seus critérios de aceite não são recursos ou testes já realizados. Consulta em 04/12/2026, sem contas de produto, alterações no app ou envio de telemetria. [Fontes e trilha de evidência](fontes.md).
