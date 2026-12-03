# Recortes históricos do SERIAL SAVER

Os bytes abaixo vêm das capturas originais; `…` marca o que ficou fora.

## EEPROM do SolarView

| Origem histórica | Offset | Oito primeiros bytes da linha |
| --- | --- | --- |
| `0x51.txt` | `0x0000` | `FF FF FF FF FF FF FF FF …` |
| `0x50.txt` | `0x0010` | `00 00 00 00 00 00 00 00 …` |

Na linha `0x0000` de `0x50.txt`, oito dos 16 bytes eram zero e os outros
oito tinham valores não nulos. Essa contagem preserva a diferença sem
divulgar os bytes variados. Veja [como surgiram as janelas e a hipótese
de leitura](../docs/history.md#a-eeprom-do-solarview).

## Inversores em paralelo

As seis requisições abaixo vêm de pares que coexistem em cada arquivo de
transição, antes e depois do novo valor. A função era `0x17`, e as
quantidades de leitura e escrita eram nove e dez registradores. Ambos os
quadros de cada par passaram na verificação de CRC. A tabela traz
somente três palavras adjacentes da carga de escrita, não quadros
inteiros reutilizáveis.

| Origem histórica | Ajuste de reativo | Antes | Depois | Palavra destacada em decimal |
| --- | --- | --- | --- | --- |
| `sniffer_reactive_set_10.txt` | 0 → 10 | `03 E8` **`00 00`** `00 55` | `03 E8` **`00 64`** `00 55` | 0 → 100 |
| `sniffer_reactive_set_20.txt` | 10 → 20 | `03 E8` **`00 64`** `00 55` | `03 E8` **`00 C8`** `00 55` | 100 → 200 |
| `sniffer_reactive_set_60.txt` | 20 → 60 | `03 E8` **`00 C8`** `00 55` | `03 E8` **`02 58`** `00 55` | 200 → 600 |

`0x0064 = 100`, `0x00C8 = 200` e `0x0258 = 2 × 256 + 88 = 600`.
Os três valores são dez vezes o ajuste indicado em cada ensaio. No
arquivo `sniffer_reactive_set_0_disable.txt`, a mesma palavra permaneceu
`02 58` em dois tipos de quadro válidos enquanto outro campo variou.
Isso separou a procura pelo valor da procura pelo estado do ajuste.

Nos ensaios de potência ativa `3. 50%.txt` e `4. 7%.txt`, a mesma
posição dessa família de quadros ficou em `00 00`. Os arquivos
`limitation0.txt`, `limitation16.txt` e `limitation27.txt` também
mantiveram esse campo em zero. É um contraste útil: o teste de limitação
ativa não reproduziu o padrão de reativo. Veja [o contexto do
barramento paralelo](../docs/history.md#inversores-em-paralelo).

## Medidor DTSU666

Em `dtsu666_29102025_1439` há pares de pedido e resposta da função
`0x03` com CRC válido. O mesmo valor também aparece nas gravações
passivas `sniffer_dtsu666.txt` e `sniff_dtsu666_2.txt`.

| Etapa | Fragmento | Leitura |
| --- | --- | --- |
| Pedido | `… 03 00 2B 00 01 …` | Função `0x03`: ler um registrador a partir do endereço `0x002B`. |
| Resposta | `… 03 02` **`53 48`** `…` | Dois bytes de dados, valor `0x5348`. |

As respostas com zero de `dtsu666.txt` e `dtsu666_2.txt` vêm da
leitura ativa com o Reader / Writer. O mesmo endereço não está
demonstrado por esses pares; a associação no comparativo com outros
DTSU666 vem das anotações históricas. Veja [por que o endereço chamou
atenção](../docs/history.md#investigação-do-dtsu666).
