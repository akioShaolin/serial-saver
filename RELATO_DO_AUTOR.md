# Relato do autor — SERIAL SAVER

*Versão editada para publicação a partir do relato original de Pedro Akio Sakuma.*

## Os bytes que escapavam da seleção

Nos primórdios da minha experiência com Modbus RTU, trabalhando com energia solar, era muito difícil ligar o que aparecia na tela ao que acontecia nos equipamentos. Eu via bytes, mas o que um dispositivo tinha pedido? O que o outro estava respondendo?

Foi no [RS485 Sniffer][sniffer] que comecei a ver que não havia mágica: havia sinais elétricos codificando um protocolo. Com o sniffer no barramento dos inversores fotovoltaicos, eu podia acompanhar a conversa no monitor serial da Arduino IDE. O firmware imprimia os bytes em hexadecimal, como texto. O problema vinha na hora de guardar uma janela de dados: as linhas ficavam se mexendo na tela e, se eu subisse para procurar o começo, o que ficava fora da tela podia sair da seleção.

Eu já usava um conversor USB–TTL baseado no FT232 para gravar o ESP8266 do [SolarView uBox][solarview] e conversar com ele. Será que dava para aproveitar a mesma interface para guardar os dados? Já existiam programas para fazer isso, mas eu não tinha privilégios de administrador na máquina de trabalho. Pedi ajuda a uma IA para criar um script em Python que gravasse o que chegava pela COM.

O script usava `pySerial`, deixava escolher a porta, a taxa de transmissão e o timeout e tinha comandos para salvar, visualizar e sair. A porta usada pelo script não podia ficar aberta ao mesmo tempo no monitor serial. Também não havia uma tela rolando em tempo real. Os LEDs do adaptador piscavam e era assim que eu sabia que a comunicação estava acontecendo. Eu guardava o texto e abria o arquivo depois para ver o que tinha chegado.

No sniffer, eu tinha reservado a UART0 para o Modbus e só tinha mais um pino livre no uBox 2.0: o GPIO14. Usei uma serial por software e fiz desse pino o TX. Por ali, o ESP só enviava a saída para o computador. Era tudo de que eu precisava: o SERIAL SAVER não tinha de responder ao barramento, só de guardar o texto que o firmware já imprimia.

## O que o SolarView tinha guardado?

O primeiro teste foi a extração da memória de um SolarView. Na placa havia uma EEPROM marcada `24M02RD`, ligada ao barramento I²C. A placa já tinha trabalhado como datalogger. Eu queria saber o que ainda restava da época em que ela registrava geração.

Eu anotara oito endereços I²C: `0x50–0x53` e `0x58–0x5B`. Sabia que o chip tinha 2 Mbit, ou 256 KiB, e na época fiz a conta de dividir por oito: 32 KiB por endereço já dariam mais de duas mil linhas com 16 bytes impressos em cada uma. Eu tinha em mente uma janela de cerca de mil linhas no monitor. Os arquivos guardados chegaram a 4.096 linhas por leitura. A [revisão técnica][eeprom] distingue a matriz de memória da página de identificação; minha conta inicial juntava as duas coisas. Para a dificuldade que eu tinha na bancada, bastava ver o volume de texto: nem fazia sentido tentar guardar aquilo selecionando no monitor.

Em sete arquivos apareciam apenas `00` e `FF`. Eu pensei que fossem regiões que não tinham sido usadas. A surpresa veio quando abri o de `0x50`: havia linhas e mais linhas com valores diferentes. Pareciam vestígios da vida anterior daquele datalogger. Era a primeira vez que eu usava o SERIAL SAVER, e já tinha material para uma investigação própria. O interpretador que ficou no acervo foi uma tentativa de agrupar os bytes e procurar padrões. Entender como os registros eram organizados ficou para outro trabalho.

## Quando mudar um ajuste mudou a conversa

Nos WEG SIW400G T100 W0 em paralelo, um inversor atuava como controlador da limitação de exportação. Ele consultava o próprio DTSU666 e conversava com os demais inversores pelo barramento reservado ao paralelismo. Eram dezenas de mensagens por segundo, repetindo e repetindo. Com ajuda de uma IA, fui separando onde uma mensagem começava e onde terminava. Depois tentava ligar alguns campos às grandezas de geração que eu via: agrupava bytes, convertia para decimal e comparava com o que estava acontecendo no equipamento.

Também experimentei mudar ajustes diretamente no inversor e voltar ao arquivo para ver onde a conversa mudava. Uma função que aparecia com frequência era a `0x17`: ela fazia uma escrita e uma leitura de registradores na mesma transação. A partir daí eu conseguia comparar palavras no mesmo lugar de uma sequência em vez de olhar para todos os bytes de uma vez. Nos ensaios de reativo, por exemplo, ajustes de 10, 20 e 60 vieram acompanhados de 100, 200 e 600 no campo que eu estava seguindo. Foi desse tipo de comparação que saíram as primeiras pistas sobre valores, escalas e comandos individuais. Os [recortes dos ensaios][paralelo] mostram a diferença.

Entre esses testes, acrescentei timestamps no sniffer. Daí em diante, as marcações de tempo apareciam no arquivo junto com as mensagens; o SERIAL SAVER guardava as duas coisas.

## O DTSU666 e um endereço fora do mapa

Depois fui para o outro canal RS485, o do medidor. Era o mesmo protocolo, mas alguns endereços que o inversor consultava no DTSU666 não estavam no mapa que eu tinha. Passei a comparar as leituras com as grandezas que apareciam no portal de monitoramento. Agarrei-me ao que dava para medir ou observar: que bytes variavam junto com uma grandeza? O que o inversor sempre voltava a consultar?

Um endereço que me chamou a atenção foi `0x002B`. Na captura do conjunto compatível, a consulta retornava `0x5348`. Na minha comparação com outros DTSU666 que usavam o mapa convencional, anotei `0x0000`. O [par preservado][dtsu] permite seguir a consulta e a resposta com `0x5348` byte a byte. Eu também achei curiosa a coincidência com a função Modbus `0x2B`, que pode ser usada na identificação de dispositivos. A função da consulta que eu tinha capturado, porém, era `0x03`. `0x002B` era o endereço do registrador.

Nem todos aqueles arquivos vieram do sniffer. Em `dtsu666.txt` e `dtsu666_2.txt` eu já usava uma das primeiras versões do [Modbus Reader / Writer][reader] para conversar diretamente com o medidor. Às vezes eu queria ouvir a pergunta que o inversor fazia; em outras, queria formular a minha.

## Quando levei a ferramenta a campo

Em uma visita de campo, levei o SERIAL SAVER e o sniffer. Ali o objetivo era resolver um problema, não estudar um protocolo. As distâncias eram grandes, com equipamentos a quilômetros uns dos outros e conversores de RS485 para fibra óptica nas pontas. O controlador tinha quatro canais: um para o medidor, um que estava inativo, um para os inversores no solo e outro para os híbridos, que usavam uma comunicação proprietária.

Uma das coisas que me chamaram a atenção foi que escutar um canal não dizia como os demais se comportavam. Em alguns, o controlador mandava instruções o tempo todo. Em outros eu via dados chegando, mas não via o mesmo tipo de comando. Também apareciam timeouts e dados estranhos no meio de respostas que chegavam normalmente. Uma das recomendações foi acertar a terminação de 120 Ω nas pontas dos trechos RS485.

De quebra, voltei com material de um controlador, inversores e medidores para estudar. Foi muito legal perceber diferenças e limitações que eu não esperava: tinha ido lá para diagnosticar uma falha e saí com perguntas que eu podia investigar depois, no arquivo, sem refazer a visita.

## O que ficou nos arquivos

Eu ainda não tinha o hábito de versionar. Fazia uma melhoria, sobrescrevia o arquivo e seguia usando. Foi assim, por exemplo, com o nome de arquivo que passou a incluir data e hora. Algumas versões intermediárias se perderam. Também voltei a algumas capturas para anotar observações; por isso a data de modificação nem sempre é a data em que os dados chegaram.

O SERIAL SAVER me deu tempo para separar duas coisas que eu tentava fazer ao mesmo tempo: acompanhar o que passava pela serial e entender aquilo depois. O [README técnico](README.md) explica como usar a versão preservada. O [histórico dos ensaios](docs/history.md) guarda as referências e as comparações que complementam este relato.

[sniffer]: https://www.galeria-2048.com.br/projetos/sniffer-rs485/
[solarview]: https://www.galeria-2048.com.br/artigos/solarview-ubox/
[reader]: https://www.galeria-2048.com.br/projetos/modbus-reader-writer/
[eeprom]: docs/history.md#a-eeprom-do-solarview
[paralelo]: examples/leituras-historicas.md#inversores-em-paralelo
[dtsu]: examples/leituras-historicas.md#medidor-dtsu666
