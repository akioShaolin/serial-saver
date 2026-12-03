# O que apareceu nas capturas

## A EEPROM do SolarView

O primeiro uso que registrei foi guardar a saída de um firmware de leitura
da memória I²C do SolarView. O levantamento usava oito endereços, de
`0x50` a `0x53` e de `0x58` a `0x5B`. Nas capturas, sete janelas
produziram apenas `00` ou `FF`, enquanto `0x50` trouxe dados variados.
Isso orientou a investigação, mas não prova que as sete regiões nunca
foram usadas nem define o significado do conteúdo de `0x50`. Guardei
o material histórico fora deste repositório.

## Dois lados de uma conversa

Nos ensaios com inversores WEG SIW400G T100 W0 em paralelo, passei a
comparar sequências recorrentes antes e depois de mudanças feitas nos
equipamentos. Entre os quadros estava a função Modbus `0x17`, que combina
leitura e escrita de múltiplos registradores em uma transação. Identificar
a [função no padrão][modbus] ajudou a separar o formato da mensagem da
pergunta que continuava aberta: o que cada campo representava naquele
sistema? Reconhecer a função não bastava para confirmar um mapa interno.

No canal do medidor DTSU666, encontrei leituras em endereços que não
correspondiam ao mapa com que eu estava trabalhando. Em pares de consulta
e resposta FC03, a leitura de `0x002B` no conjunto compatível devolvia
`0x5348`. Nas anotações dos ensaios com outros DTSU666, a comparação
aponta `0x0000`; o Reader / Writer também registrou respostas com esse
valor, mas esses trechos não trazem o mesmo par de quadros para associá-lo
ao endereço da mesma forma. Não trato a diferença como assinatura
universal de compatibilidade.

`0x002B` nesse contexto é o **endereço** em uma consulta da função
`0x03`. A função `0x2B` ocupa outro campo do quadro: a coincidência
numérica não liga as duas coisas.

## Da bancada ao campo

Em uma visita, usei o registro como apoio para o diagnóstico de enlaces
longos de RS485 com trechos em fibra óptica. Com os trechos salvos, pude
voltar às respostas que chegaram, aos timeouts e aos dados que não
batiam com o esperado. Isso ajudava a escolher o próximo ponto de
verificação; as capturas, sozinhas, não fechavam a causa das falhas.
Não acompanham este acervo público os logs, relatórios nem fotos da
instalação.

[modbus]: https://www.modbus.org/docs/Modbus_Application_Protocol_V1_1b3.pdf#page=38
