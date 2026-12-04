# Tombolo: bots agendados e diagnóstico de apps mobile

Este dossiê apoia duas decisões independentes. Para agendar um bot, importa saber se a tarefa ocorreu e se é seguro repeti-la. Para investigar um app Android ou iOS, importa saber qual falha afetou qual build e que evidência sustenta a conclusão.

| Pergunta | Começar por | Primeira entrega proposta |
|---|---|---|
| Como agendar sem perder ou duplicar trabalho? | [Bots e agendamento](bots-agendamento.md): produtos comparados, retomada após suspensão, recibos e política de atraso. | Executor local com histórico e recibo; depois agenda com fuso, limites e aprovação para efeitos externos. |
| O que quebrou nesta versão do app e qual o próximo passo? | [Diagnóstico de crashes e erros de apps Android e iOS](observabilidade.md): sinais por plataforma, Crashlytics versus Datadog, fontes das lojas, leitura autorizada e limites. | Importação local de um resumo sanitizado, lista por impacto e detalhe com evidência ou lacuna. Só depois avaliar um conector de produção para o app autorizado. |

O segundo capítulo trata do **aplicativo que a pessoa analisa**, não de instrumentar o Tombolo. Um relato local ajuda a investigar uma ocorrência; não mede sozinho incidência em produção. As propostas de interface e os casos sintéticos são critérios futuros, não recursos entregues nem testes já executados.

[Fontes e trilha de evidência](fontes.md) · Consulta documental pública em 04/12/2026, sem acesso a apps privados ou contas de observabilidade.
