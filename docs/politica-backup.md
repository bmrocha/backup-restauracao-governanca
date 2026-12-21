# Política de backup aplicada pelo projeto

Esta é a política simplificada que o código cobra. Ela é um ponto de partida de demonstração, não a política completa de uma organização real.

## Regra central

Backup sem restauração testada, aprovada, com evidência registrada e dentro da janela da criticidade não conta como protegido. Job verde no painel não muda isso.

## Cópias: 3-2-1 simplificado

Cada sistema precisa de pelo menos três cópias, em pelo menos dois tipos de mídia, com pelo menos uma cópia fora do local principal. O registro também guarda se a cópia é imutável, informação que aparece na avaliação e pode virar exigência em uma política mais dura, junto com cópia offline.

## Evidência do backup

O último backup precisa de checksum SHA-256 bem formado, tamanho de artefato maior que zero e criptografia declarada. Nesta demonstração a conferência é de formato. Em produção, o passo seguinte é recalcular o hash do artefato e comparar.

## RPO

A idade do último backup concluído não pode passar do RPO em horas definido para o sistema. Passou, o motivo entra no relatório e a situação cai para atenção ou crítico, conforme a criticidade, desde que a restauração esteja válida.

## Janela de teste de restauração

Sistema crítico testa a cada 30 dias. Alto, 60. Médio, 90. Baixo, 180. O teste só vale aprovado e com evidência registrada, como um identificador de chamado, ata ou registro de execução. A agenda mostra a data limite do próximo teste e o atraso em dias de quem já venceu.

## Classificação

Protegido é quem passa em tudo. Atenção é quem tem restauração válida, criticidade média ou baixa e alguma falha restante. Crítico é o mesmo caso em criticidade alta ou crítica. Não protegido é quem falha na regra central, sem exceção.

## O que esta política não cobre

Retenção e descarte, RTO, ordem de restauração entre sistemas dependentes, teste em ambiente isolado, proteção contra ransomware além da marca de imutável, e responsáveis por aprovar exceção. Organização real precisa definir cada um desses pontos e registrar quem aprovou o quê.
