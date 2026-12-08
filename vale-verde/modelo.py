"""Regras do jogo: independentes da janela e dos gráficos."""
LARGURA, ALTURA = 20, 13
ENTRADA = (13, 6)

class Mundo:
    def __init__(self):
        self.jogador = (2, 6)
        self.inventario = {'madeira': 0, 'pedra': 0}
        self.selecionado = 'madeira'
        self.blocos = {}
        self.alvos = {}
        self.passos = 0
        self.recursos_coletados = 0
        self.blocos_colocados = 0
        for y in range(5, 9):
            for x in range(13, 17):
                if (x in (13, 16) or y in (5, 8)) and (x, y) != ENTRADA:
                    canto = x in (13, 16) and y in (5, 8)
                    self.alvos[(x, y)] = 'pedra' if canto else 'madeira'
        for pos in [(3, 2), (6, 3), (4, 8), (8, 10), (10, 2), (17, 2), (18, 10), (2, 10)]:
            self.blocos[pos] = 'arvore'
        for pos in [(7, 6), (10, 8), (11, 4), (5, 11), (17, 11), (18, 4)]:
            self.blocos[pos] = 'rocha'
        self.mensagem = 'Explore o vale e colete materiais.'

    def dentro(self, pos):
        x, y = pos
        return 0 <= x < LARGURA and 0 <= y < ALTURA

    def perto(self, pos):
        x, y = self.jogador
        return self.dentro(pos) and abs(x-pos[0]) + abs(y-pos[1]) == 1

    def mover(self, dx, dy):
        if abs(dx) + abs(dy) != 1:
            return False
        x, y = self.jogador
        destino = (x+dx, y+dy)
        if self.dentro(destino) and destino not in self.blocos:
            self.jogador = destino
            self.passos += 1
            return True
        return False

    def coletar(self, pos):
        if not self.perto(pos):
            self.mensagem = 'Aproxime-se do recurso para coletar.'
            return False
        bloco = self.blocos.get(pos)
        if bloco is None:
            self.mensagem = 'Não há nada para coletar aqui.'
            return False
        material, quantidade = {'arvore': ('madeira', 3), 'rocha': ('pedra', 2),
                                'madeira': ('madeira', 1), 'pedra': ('pedra', 1)}[bloco]
        self.inventario[material] += quantidade
        if bloco in ('arvore', 'rocha'):
            self.recursos_coletados += quantidade
        del self.blocos[pos]
        self.mensagem = f'+{quantidade} {material}!'
        return True

    def colocar(self, pos):
        if not self.perto(pos):
            self.mensagem = 'Aproxime-se do espaço para construir.'
            return False
        if pos in self.blocos:
            self.mensagem = 'Este espaço já está ocupado.'
            return False
        material = self.selecionado
        if self.inventario[material] == 0:
            self.mensagem = 'Colete mais ' + material + '.'
            return False
        self.blocos[pos] = material
        self.inventario[material] -= 1
        self.blocos_colocados += 1
        if self.concluido:
            self.mensagem = 'Missão cumprida! Abrigo construído.'
        elif pos == ENTRADA:
            self.mensagem = 'A entrada precisa ficar livre.'
        elif pos in self.alvos and self.alvos[pos] != material:
            self.mensagem = 'Material diferente da planta. Você pode recuperá-lo.'
        else:
            self.mensagem = 'Bloco colocado!'
        return True

    def faltam(self, material):
        """Quantidade ainda necessária na planta (não conta o inventário)."""
        return sum(mat == material and self.blocos.get(pos) != mat
                   for pos, mat in self.alvos.items())

    @property
    def progresso(self):
        return sum(self.blocos.get(pos) == material for pos, material in self.alvos.items())

    @property
    def concluido(self):
        return self.progresso == len(self.alvos) and ENTRADA not in self.blocos
