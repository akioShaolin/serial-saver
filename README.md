# SERIAL SAVER

Eu conseguia ver os quadros Modbus no monitor serial da Arduino IDE, mas
guardar um trecho mais longo era outra história. A tela continuava rolando,
e a seleção se perdia na hora de copiar. O [RS485 Sniffer][sniffer] já
mandava o tráfego para o computador como texto. Faltava um jeito de guardar
essa saída para ler com calma depois.

Eu já usava um adaptador USB–TTL com FT232 para gravar o ESP8266 de um
[SolarView uBox][solarview]. Instalar outro programa gráfico no computador
de trabalho não era simples, então, com ajuda de uma IA, fiz um script em
Python com [pySerial][pyserial]. Ele abre a porta, acumula o texto que chega
e grava quando eu peço. A observação do RS485 ficava a cargo do hardware e
do firmware: o script não interpreta Modbus nem age como intermediário.

## Instalação e uso

Com Python 3, abra um terminal na raiz do repositório:

```sh
python -m pip install -r requirements.txt
python serial_saver.py --help
```

Exemplos (troque a porta e a taxa pelas da fonte que está enviando o texto):

```sh
python serial_saver.py
python serial_saver.py COM6 115200 --timeout 0.1
python serial_saver.py /dev/ttyUSB0 9600
```

Sem porta, o programa lista as detectadas e pede um índice. A taxa padrão
é **115200 baud**. O timeout de leitura padrão é **0,1 s**, não um limite para
a sessão nem um delimitador de quadros. São usados os padrões 8N1 do
pySerial: oito bits de dados, sem paridade e um bit de parada. Nesse arranjo
o adaptador recebia a saída TTL do ESP8266; a taxa selecionada no script
precisa corresponder à saída do ESP, não necessariamente à do barramento
RS485 que ele está observando. Feche o monitor serial e outros programas
que estejam utilizando a mesma porta.

| Comando | Efeito |
| --- | --- |
| `save` | Grava na pasta atual com um nome local no formato `data_AAAAMMDD_HHMMSS.txt`. |
| `save caminho.txt` | Grava no caminho escolhido; substitui um arquivo existente com o mesmo nome. |
| `show` ou `dump` | Mostra até os últimos 1.000 caracteres, sem limpar o buffer. |
| `clear` | Descarta o conteúdo que está em memória, sem gravar. |
| `exit`, `quit` ou `q` | Encerra sem gravação automática. |

Uma thread lê a serial enquanto o terminal aguarda comandos. O arquivo é
gravado em UTF-8. Depois de um `save` bem-sucedido, só saem da memória os
blocos que foram gravados; o que chegou durante a escrita fica para a
próxima vez. Se a gravação falhar, o buffer é preservado, mas o arquivo de
destino pode ficar incompleto. `show` é uma prévia sob demanda, não uma
exibição em tempo real. O script também não acrescenta carimbos de tempo
aos dados recebidos: quando aparecem na captura, vieram do emissor.

## Limites e manutenção

- É um **gravador de texto**, não uma captura binária sem perdas. Cada
  leitura é decodificada separadamente; bytes inválidos e até um caractere
  UTF-8 dividido entre leituras podem virar `�`. As sequências
  hexadecimais que o firmware já imprime em ASCII são outro caso: elas
  entram no script como texto.
- O buffer não tem limite de tamanho. Salve em intervalos, sobretudo em
  sessões longas, e evite nomes repetidos: dois salvamentos automáticos no
  mesmo segundo usam o mesmo caminho.
- Uma falha na serial encerra a thread; o terminal pode ainda estar à
  espera de entrada. Não há reconexão nem salvamento de emergência.
- A versão histórica já usava 115200, embora a ajuda dissesse 9600. Nesta
  preparação, alinhei a ajuda ao código, corrigi a unidade do contador
  (caracteres) e a corrida que podia apagar dados recebidos durante
  `save`. Também passei a encerrar a leitura ao fechar a entrada padrão.
  A estrutura original, com dois fluxos e gravação por comando, permanece.

## O que guardei com a ferramenta

Usei o script para registrar o que a bancada enviava durante a extração da
EEPROM de um SolarView e para rever quadros de inversores operando em
paralelo. Também houve investigações com medidores DTSU666 e uma visita
de campo com enlaces longos de RS485 e conversores para fibra óptica.
O [histórico](docs/history.md) separa essas experiências e explica onde
entrou o [Modbus Reader / Writer][reader], que efetivamente enviava
consultas em alguns testes.

O projeto fica como registro histórico. Ele ajudou a formar o modo de
trabalhar que depois apareceu no [tr_serialProxy][proxy], uma ferramenta
que também retransmite dados. Isso descreve a influência, não uma
afirmação de reaproveitamento do código.

## Exemplos, privacidade e licença

- [Saída sintética de bancada](examples/synthetic-capture.txt): exemplo do
  texto que poderia chegar pela serial; não abre uma porta e não reproduz
  uma captura real.
- [Interpretador experimental](experiments/eeprom-interpreter/README.md):
  tentativa independente de explorar blocos de um hexdump, não um
  decodificador confirmado.
- Dumps históricos, planilhas, relatórios com identificadores, fotos de
  campo e logs de instalações não fazem parte deste repositório. Mantenha
  as suas próprias capturas fora da árvore do Git.
- [Licença MIT](LICENSE) — Pedro Akio Sakuma, 2025. A licença cobre o
  material autoral deste repositório; não autoriza redistribuir firmware,
  documentos ou registros privados de terceiros.

Veja também a página do [SERIAL SAVER na Galeria -2048][galeria].

[galeria]: https://www.galeria-2048.com.br/projetos/serial-saver/
[sniffer]: https://www.galeria-2048.com.br/projetos/sniffer-rs485/
[solarview]: https://www.galeria-2048.com.br/artigos/solarview-ubox/
[reader]: https://www.galeria-2048.com.br/projetos/modbus-reader-writer/
[proxy]: https://www.galeria-2048.com.br/projetos/tr-serial-proxy/
[pyserial]: https://pyserial.readthedocs.io/en/latest/pyserial_api.html
