# BlockBot

No BlockBot, você programa um pequeno robô para coletar cristais, desviar de obstáculos e construir estruturas. Em vez de controlar seus movimentos diretamente, você escolhe as instruções que ele deve seguir e acompanha o resultado no mapa.

<img width="1287" height="839" alt="image" src="https://github.com/user-attachments/assets/cc4a520c-8598-43b6-a324-ca092c262f44" />

O jogo foi feito em Python com Pygame e tem cinco fases. As primeiras trabalham com sequências de comandos; nas últimas, os laços de repetição ajudam a resolver construções maiores sem precisar escrever a mesma instrução várias vezes.

## Como jogar

Escolha uma fase no topo da tela e monte seu programa no painel lateral. A seta amarela ao lado do robô indica para onde ele está voltado. Os quadrados marcados no mapa mostram os locais de construção.

| Comando | O que faz |
| --- | --- |
| Avançar | Move o robô uma célula para a frente |
| Esquerda / Direita | Gira o robô 90 graus sem mudar de posição |
| Coletar | Recolhe o cristal da célula atual |
| Construir | Coloca um bloco na célula atual, se houver material |
| Repetir / Fim do laço | Repete as instruções entre os dois comandos de 2 a 9 vezes |

É possível mudar a ordem das instruções, ajustar o número de repetições e remover comandos antes de executar. Se alguma ação falhar, o robô para e o jogo destaca a instrução que causou o problema. O botão Reiniciar devolve o robô à posição inicial sem apagar o programa.

Use **Espaço** para executar ou pausar, **Enter** para avançar um passo, **R** para reiniciar e **H** para consultar a dica da fase. Também há controles equivalentes na interface. O progresso e os programas de cada fase são mantidos enquanto o jogo estiver aberto.

## Como executar

Instale o [Python](https://www.python.org/downloads/) (recomenda-se a versão 3.10 a 3.13). No Windows, abra `iniciar.bat`. Se necessário, o inicializador tentará instalar o Pygame.

Pelo terminal, dentro da pasta do BlockBot:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Sobre o código

A interface e os sprites do jogo estão no `main.py`. O `modelo.py` contém as fases, as regras de movimentação e a lógica que transforma os laços em uma sequência de ações. O arquivo `test_modelo.py` reúne testes para as cinco fases e para situações como caminhos bloqueados, falta de materiais e laços incompletos.

Para executar os testes:

```bash
python -m unittest -v
```
