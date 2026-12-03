# O que apareceu nas capturas do SERIAL SAVER

O [relato na Galeria -2048][galeria] segue a história da ferramenta. Aqui
ficam as comparações que fiz com os arquivos e o caminho para os
[recortes reais](../examples/leituras-historicas.md).

## Antes de ter um gravador

No começo, ler o monitor serial da Arduino IDE era como ouvir uma conversa
sem saber onde começava a pergunta. O [RS485 Sniffer][sniffer] podia observar
o barramento dos inversores e mandar os bytes, já impressos em hexadecimal,
para o computador. Na hora de copiar, no entanto, a tela continuava rolando.
Se eu voltasse para procurar o começo do trecho, a seleção podia desaparecer.

Já usava um adaptador USB–TTL com FT232 para gravar o ESP8266 do SolarView.
Dediquei a UART0 ao Modbus e usei o GPIO14 do uBox 2.0 como TX de uma serial por
software. Por essa saída, o ESP podia mandar texto sem ter que receber nada
do gravador. Como eu não tinha privilégio de administrador para instalar
outro aplicativo na máquina de trabalho, pedi ajuda a uma IA para montar
um script em Python com pySerial. Não havia monitor ao vivo: os LEDs do
adaptador piscavam, e eu só via o resultado quando pedia para mostrar ou
salvar o que tinha chegado.

## A EEPROM do SolarView

O primeiro uso registrado foi a extração da EEPROM de um SolarView que já
havia trabalhado como datalogger. Achei a marcação `24M02RD` e me perguntei
o que ainda podia estar guardado ali. O firmware imprimia 16 bytes por
linha. Os arquivos de texto vão de `0000` a `FFFF`: **4.096 linhas** por
arquivo, mais do que era cômodo conferir no monitor serial.

![Detalhe da placa do SolarView com a EEPROM circulada em vermelho.](../assets/imagens/eeprom-solarview.webp)

*Recorte da foto de bancada: a EEPROM que eu queria ler, ao lado da bateria.*

Eu tinha visto oito endereços, `0x50–0x53` e `0x58–0x5B`, e na época
dividi os 256 KiB do chip por oito. A [tabela de endereçamento da ST][st]
mostra o que essa conta escondia: com E2 baixo, o primeiro grupo contém
os bits altos de endereço da matriz de 2 Mbit; o segundo seleciona a
página de identificação, na qual esses dois bits não selecionam
quadrantes da matriz. Um arquivo de 64 KiB vindo da rotina de leitura não
significa que existam 64 KiB úteis e independentes em cada endereço I²C.

As oito saídas e a planilha de trabalho foram guardadas. Sete saídas
continham só `00` e/ou `FF`; em `0x50` apareciam regiões variadas. Logo
na primeira linha desse arquivo, metade dos bytes era zero e metade
não. Encontrei ali o que pareciam vestígios do tempo em que o SolarView
registrava geração. O [interpretador](../experiments/eeprom-interpreter/)
foi uma tentativa de agrupar os bytes e achar padrões, não o mapa final
dessa memória. Há [dois recortes de preenchimento][eeprom] que mostram
o formato sem divulgar os registros.

## Inversores em paralelo

Nos WEG SIW400G T100 W0, um inversor assumia o papel de controlador da
limitação de exportação. Ele consultava seu medidor, e os inversores
conversavam entre si por outro barramento. A quantidade de mensagens
repetidas impressionava. Separar os quadros foi o primeiro passo para
comparar o que eu via na geração com os números do barramento. Eu
tentava ler os bytes isolados, agrupá-los ou converter para decimal até
ver o que fazia sentido. Em outros ensaios, mudei ajustes diretamente
no equipamento e procurei o que acompanhava cada alteração.

![Painel frontal de um WEG SIW400G T100 W0 com o logotipo e os LEDs visíveis.](../assets/imagens/face-weg-siw400g.webp)

*Um dos inversores WEG usados para comparar o tráfego do barramento paralelo.*

A [função `0x17`][modbus] faz leitura e escrita na mesma transação. Na
família de requisições usada na comparação de reativo, os campos de
quantidade indicavam nove registradores lidos, dez escritos e 20 bytes
de escrita. O CRC-16/Modbus foi conferido no quadro completo antes de
selecionar os fragmentos. A palavra destacada é big-endian: o byte mais
significativo vem primeiro. Ajustes 10, 20 e 60 corresponderam a 100, 200
e 600 na palavra observada. O arquivo em que desabilitei o reativo ainda
mostra `02 58` enquanto a palavra vizinha muda. Em vez de atribuir as
duas coisas ao mesmo número, passei a olhar o ajuste e o estado como
perguntas separadas.

As capturas de limitação ativa rotuladas **50%** e **7%** não mostraram
uma mudança equivalente nessa palavra. Eram ensaios diferentes: o
[comparativo][paralelo] explica por que a relação de dez para um ficou
associada ao teste de reativo. Mais adiante, o carimbo de tempo que
acrescentei no sniffer passou a entrar junto com as linhas gravadas;
não era gerado pelo SERIAL SAVER.

## Investigação do DTSU666

Mudei a escuta para a ligação do medidor com o inversor. Alguns endereços
não apareciam no mapa de registradores que eu consultava. Como eu sabia
quais grandezas o portal mostrava, comparava o tráfego com o que via
na tela para tentar identificar as leituras.

O [par de quadros selecionado][medidor] liga uma consulta FC03 para
`0x002B` à resposta `0x5348`. Nas minhas anotações de outros DTSU666,
ficou a comparação com `0x0000`. Os registros `dtsu666.txt` e
`dtsu666_2.txt` vieram de uma versão inicial do [Modbus Reader / Writer][reader].
Eles contêm respostas com zeros, mas não o mesmo par pedido/resposta
para vincular `0x0000` ao endereço da mesma maneira. A coincidência com
`0x2B` me chamou a atenção na época; na mensagem, porém, a função era
`0x03`, e `0x002B` era o endereço consultado.

## Diagnóstico em campo

Uma visita tirou a ferramenta do contexto de bancada. Os equipamentos
estavam a quilômetros de distância, ligados por trechos RS485 e
conversores para fibra óptica. O controlador separava quatro canais:
medidor, um canal inativo, um grupo de inversores no solo e outro de
inversores híbridos com comunicação proprietária. Eu queria descobrir
em quais trechos a conversa ainda chegava.

No medidor, o padrão recorrente mais limpo alternava consultas FC03 de
oito bytes com respostas de 45. Na captura do grupo de inversores havia
mais comprimentos diferentes, ainda com quadros FC03 reconhecíveis. No
grupo híbrido, apareciam blocos bem maiores e eu não conseguia separar
pedidos e respostas pelo mesmo formato. Em alguns momentos eu via
respostas; em outros, esperas sem resposta ou dados que pareciam
estranhos. Uma recomendação foi conferir a terminação de 120 Ω nas
extremidades dos trechos RS485. A vantagem prática do arquivo era
conseguir comparar os canais depois, sem refazer toda a captura.

Por privacidade, esse contraste fica na descrição. As capturas completas
de campo, os identificadores dos equipamentos e as imagens das instalações
não fazem parte deste repositório.

## O que se preservou

Eu ainda não tinha o hábito de versionar. Fiz melhorias sobre o mesmo
arquivo, como dar ao nome a data e a hora, e anotei alguns registros
depois de gravá-los. A data em que um arquivo mudou nem sempre é a data
do ensaio. Já a ideia de separar o momento de registrar do momento de
interpretar continuou no meu trabalho e reapareceu mais tarde no
[tr_serialProxy][proxy], que também retransmite os dados.

[galeria]: https://www.galeria-2048.com.br/projetos/serial-saver/
[sniffer]: https://www.galeria-2048.com.br/projetos/sniffer-rs485/
[reader]: https://www.galeria-2048.com.br/projetos/modbus-reader-writer/
[proxy]: https://www.galeria-2048.com.br/projetos/tr-serial-proxy/
[st]: https://www.st.com/resource/en/datasheet/m24m02-dr.pdf#page=9
[modbus]: https://www.modbus.org/file/secure/modbusprotocolspecification.pdf#page=38
[eeprom]: ../examples/leituras-historicas.md#eeprom-do-solarview
[paralelo]: ../examples/leituras-historicas.md#inversores-em-paralelo
[medidor]: ../examples/leituras-historicas.md#medidor-dtsu666
