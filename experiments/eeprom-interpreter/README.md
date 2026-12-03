# Interpretador experimental de EEPROM

`interpretador.py` foi uma tentativa de procurar estruturas em um hexdump.
Ele agrupa os dados em blocos, procura texto ASCII, possíveis identificadores
e valores numéricos em posições diferentes, e gera um CSV e um relatório
em texto. O tamanho padrão de 70 bytes era uma hipótese, não um formato
identificado. A saída contém candidatos, não campos decodificados.

O leitor aceita linhas hexadecimais com ou sem offsets. Sua regra de
reserva pode ler texto anotado como bytes, e o último par hexadecimal em
uma linha com offset pode ficar de fora quando não há espaço após ele.
Não use essa reconstrução como cópia fiel da memória.

O experimento usa só a biblioteca padrão do Python. Para testar com
material próprio, passe um hexdump e indique caminhos de saída fora
deste repositório. O relatório pode revelar IDs ou outros dados sensíveis
da entrada. Nenhum dump histórico acompanha o script.
