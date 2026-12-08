# Defesa contra tentativas de autenticação | Desafio DIO

Este projeto adapta o desafio de Kali Linux e Medusa para estudar como tentativas de adivinhação de senhas aparecem nos registros e como validar uma medida de mitigação. A parte prática usa Python e resultados fictícios de autenticação, inteiramente em memória. FTP, DVWA e SMB são cenários de análise. A execução registrada foi a da demonstração local, sem VMs, conexões de rede ou serviços reais.

## Ambiente de referência

O desenho do enunciado usa duas VMs no VirtualBox: Kali Linux como estação de auditoria, onde o Medusa é apresentado como ferramenta de teste de autenticação, e Metasploitable 2 como ambiente vulnerável para os serviços de estudo. O DVWA representa a autenticação por formulário.

No VirtualBox, o modo **Host-only** permite comunicação entre VMs e com o computador hospedeiro. O modo **Rede Interna** permite comunicação entre as VMs participantes e deixa o hospedeiro fora desse segmento. Se a atividade exigir Host-only, a configuração de referência coloca ambas as VMs na mesma rede Host-only, sem adaptadores adicionais em bridge ou NAT e sem encaminhamento de portas. Esta topologia é documentada como referência e ficou fora da execução.

## Cenários e controles

| Cenário | Sinal esperado nos registros | Medidas de prevenção e detecção |
| --- | --- | --- |
| FTP | Várias falhas para uma conta em uma janela curta. Um sucesso posterior merece investigação. | Restringir a origem no firewall, eliminar contas compartilhadas, limitar tentativas e avaliar migração para SFTP para proteger credenciais em trânsito. |
| Formulário web (DVWA) | Falhas repetidas na mesma conta ou uma origem concentrando falhas em várias contas. | Combinar limites por conta e origem, usar respostas externas genéricas e habilitar MFA quando disponível. Registrar o motivo internamente sem guardar senhas. |
| SMB | Poucas falhas por conta, mas muitas contas distintas na mesma janela. Diferenças nas respostas de autenticação ou acesso anônimo a listas podem revelar contas. | Restringir SMB a redes autorizadas, revisar acesso de convidado e permissões de consulta de contas, aplicar políticas de autenticação e correlacionar falhas entre contas. |

A força bruta procura adivinhar uma senha por meio de tentativas sucessivas. Uma tentativa baseada em dicionário usa candidatos de uma lista. No *password spraying*, uma ou poucas senhas são tentadas em muitas contas, de modo que cada conta pode ficar abaixo do limite individual. A enumeração identifica quais contas existem, por exemplo, quando o serviço dá respostas diferentes para contas válidas e inexistentes.

## Demonstração reproduzível

Requisito: Python 3, apenas com a biblioteca padrão. Na raiz do projeto:

```bash
python3 demo.py
```

A demonstração recebe eventos fictícios com conta, instante em segundos e um indicador de validade da credencial. Três falhas por conta dentro de 60 segundos ativam um bloqueio de 30 segundos. Esses números foram escolhidos para ilustrar o comportamento. O terceiro evento retorna “recusado” e ativa o bloqueio para eventos subsequentes. As mensagens são resultados internos do teste.

| Verificação | Resultado observado |
| --- | --- |
| Três falhas para a conta A | Três recusas. |
| Credencial válida da conta A durante o bloqueio | Acesso bloqueado. |
| Credencial válida da conta B durante o bloqueio da conta A | Acesso aceito. |
| Credencial válida da conta A no instante de expiração | Acesso aceito. |

A [saída do terminal](evidencias/execucao.txt) registra as seis verificações. “Aceito” representa a decisão da política simulada. O código mantém estado em memória e foi executado com um relógio fictício. Em um serviço real, a política precisaria tratar armazenamento compartilhado, concorrência e mensagens externas consistentes.

## Reflexão

O bloqueio por conta reduz tentativas concentradas, mas pode interromper o acesso legítimo quando terceiros provocam falhas deliberadamente. O teste também mostra por que um controle que isola as contas precisa ser acompanhado de alertas que correlacionem eventos entre contas. Para investigar, convém registrar horário, serviço, conta, origem e resultado da autenticação, com acesso restrito aos registros.

## Referências

- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
- [OWASP Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)
- [Oracle VirtualBox User Guide — Networking](https://download.virtualbox.org/virtualbox/7.1.14/UserManual.pdf#page=162)
- [Microsoft — Account Lockout Policies](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-gpsb/2cd39c97-97cd-4859-a7b4-1229dad5f53d)
