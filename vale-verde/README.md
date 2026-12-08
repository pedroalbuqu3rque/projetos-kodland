# Vale Verde

Vale Verde é um jogo 2D de exploração e construção inspirado no Minecraft. Você começa com a mochila vazia e precisa encontrar madeira e pedra pelo vale para construir seu primeiro abrigo.

<img width="1284" height="841" alt="image" src="https://github.com/user-attachments/assets/089a43e3-d327-4208-9926-6b49de1336a1" />

O mapa tem uma pequena planta que indica onde colocar cada material. São sete blocos de madeira e quatro de pedra, e a entrada precisa permanecer livre. Se você colocar um bloco no lugar errado, pode retirá-lo e reaproveitar o material.

## Como jogar

| Controle | Ação |
| --- | --- |
| WASD ou setas | Mover o personagem |
| Clique esquerdo | Coletar recursos ou retirar blocos |
| Clique direito | Colocar um bloco |
| 1 / 2 | Selecionar madeira ou pedra |
| Roda do mouse | Alternar o material selecionado |
| Esc | Pausar ou retomar a partida |

Para coletar ou construir, fique ao lado da célula desejada. Também é possível trocar de material clicando diretamente na mochila. Quando o abrigo estiver pronto, o jogo mostra as estatísticas da partida.

## Como executar

Instale o [Python](https://www.python.org/downloads/) (recomenda-se a versão 3.10 a 3.13). No Windows, abra `iniciar.bat`. Se o Pygame ainda não estiver instalado na versão do Python utilizada, o inicializador tentará instalá-lo.

Para executar pelo terminal, entre na pasta do Vale Verde e rode:

```bash
python -m pip install -r requirements.txt
python main.py
```

## Sobre o código

O jogo foi feito em Python com Pygame. O cenário, o personagem e os demais elementos em pixel art são desenhados pelo próprio código, sem arquivos de imagem externos.

O `main.py` cuida da interface, das animações e dos controles. Já o `modelo.py` concentra as regras da movimentação, do inventário e da construção. Essa separação permite testar a missão sem abrir a janela do jogo.

Para executar os testes, na mesma pasta:

```bash
python -m unittest -v
```
