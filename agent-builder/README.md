# Agent Builder

Um exercício de automação para o Minecraft Education. A ideia é programar o Agent para construir uma parede de arenito de seis blocos de largura por três de altura, usando dois laços de repetição.

O laço externo percorre as fileiras, enquanto o interno posiciona os blocos de cada uma. Entre as fileiras, o robô volta ao início e sobe um bloco.

## Simulador

O arquivo `simulador.py` representa a construção em uma grade de coordenadas. Ele funciona com Python comum e não exige uma instalação do Minecraft:

```bash
python simulador.py
```

É possível mudar as dimensões da parede nas variáveis `largura` e `altura` e observar o resultado no terminal.

## Minecraft Education

O arquivo `agent.py` foi preparado para o editor Python do MakeCode, acessível pelo Code Builder do Minecraft Education. Ele utiliza a API do jogo e não funciona no interpretador Python convencional.

Para experimentar, abra um mundo plano em modo criativo, acesse o Code Builder com a tecla `C`, selecione MakeCode e cole o conteúdo de `agent.py` no editor Python. Execute o código e digite `parede` no chat do jogo, em um local livre.

Referência: [MakeCode para Minecraft](https://minecraft.makecode.com/reference/agent).
