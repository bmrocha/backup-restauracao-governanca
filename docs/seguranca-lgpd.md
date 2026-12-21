# Segurança e LGPD

## O que o código faz para se proteger

A entrada é um arquivo JSON local. O carregamento limita o tamanho a 5 MB, exige os campos obrigatórios, rejeita id de job duplicado, criticidade fora da lista e RPO não positivo. Data malformada gera erro claro em vez de avaliação silenciosa errada.

O relatório HTML escapa todo texto vindo do arquivo, como nome de sistema e motivos. Um nome de sistema com marcação não vira código na página de quem abre o relatório. Há teste automatizado cobrindo esse escape.

O projeto não acessa rede, não executa comando externo, não guarda senha nem chave e não escreve fora do arquivo de saída que o usuário pede na CLI.

## O que continua sendo responsabilidade de quem usa

O arquivo de registros é sensível por natureza. Ele lista sistemas, criticidade, onde estão as cópias e há quanto tempo a restauração não é testada. Isso é um mapa de fragilidade. Em uso real, ele fica fora de repositório público, com acesso restrito a quem opera backup e governança.

Evidência declarada não é evidência verificada. O código confere o formato do checksum e a declaração de criptografia. Confirmar que o artefato existe, que o hash bate e que a chave de criptografia está guardada em lugar seguro é processo da organização.

## LGPD

Backup com dado pessoal é tratamento de dado pessoal. Finalidade, base legal, prazo de retenção, descarte, criptografia, controle de acesso e registro de quem acessou precisam estar definidos. Teste de restauração também trata dado: restaurar base real em ambiente de teste sem controle cria uma cópia nova do dado fora do lugar. A política da organização deve dizer onde o teste pode acontecer, com qual dado e por quanto tempo a cópia de teste vive.

Este projeto ajuda em uma parte concreta: cobrar, com data e motivo, se a restauração foi testada e se a evidência existe. Ele não substitui política de privacidade, plano de resposta a incidente nem avaliação jurídica.
