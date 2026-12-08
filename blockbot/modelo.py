"""Regras do BlockBot, sem dependência da interface gráfica."""
from dataclasses import dataclass

COLUNAS, LINHAS = 10, 8
DIRECOES = ((1, 0), (0, 1), (-1, 0), (0, -1))
ACOES = {'avancar': 'Avançar', 'esquerda': 'Virar à esquerda', 'direita': 'Virar à direita',
         'coletar': 'Coletar', 'construir': 'Construir'}
LIMITE = 500

@dataclass(frozen=True)
class Fase:
    nome: str
    objetivo: str
    dica: str
    inicio: tuple
    alvos: frozenset
    recursos: tuple = ()
    estoque: int = 0
    obstaculos: frozenset = frozenset()

FASES = (
    Fase('Primeiros passos', 'Preencha os três espaços amarelos com blocos.',
         'Avance até um alvo e use Construir. Repita até completar a linha.', (1,3),
         frozenset((x,3) for x in range(2,5)), estoque=3),
    Fase('Coleta de recursos', 'Colete três cristais e construa a linha indicada.',
         'Ande sobre os cristais e use Coletar. Vire para chegar aos alvos.', (1,2),
         frozenset((x,4) for x in range(2,5)), tuple(((x,2),1) for x in range(2,5))),
    Fase('O poder dos laços', 'Construa uma linha de seis blocos usando repetição.',
         'Experimente Repetir 6, Avançar, Construir, Fim do laço.', (1,4),
         frozenset((x,4) for x in range(2,8)), estoque=6),
    Fase('Contornando o vale', 'Passe pelas rochas, colete e construa dois blocos.',
         'As rochas bloqueiam o caminho. Use as curvas para contorná-las.', (1,3),
         frozenset(((6,3),(7,3))), (((3,2),1),((4,2),1)),
         obstaculos=frozenset(((3,3),(4,3),(5,3)))),
    Fase('A grande construção', 'Construa o contorno de um quadrado 4 × 4.',
         'Quatro lados iguais: combine um laço de 4 com outro de 3 e uma curva.', (2,2),
         frozenset((x,y) for x in range(2,6) for y in range(2,6) if x in (2,5) or y in (2,5)), estoque=12),
)

class ErroPrograma(ValueError):
    pass


def compilar(programa):
    """Transforma comandos e laços em uma sequência de ações com índices de origem."""
    pilha = [[]]
    contagens = []
    for i, (acao, n) in enumerate(programa):
        if acao == 'repetir':
            if not isinstance(n,int) or not 2 <= n <= 9:
                raise ErroPrograma('Escolha uma repetição entre 2 e 9.')
            if len(pilha) >= 6:
                raise ErroPrograma('Use no máximo cinco laços encaixados.')
            pilha.append([]); contagens.append(n)
        elif acao == 'fim':
            if len(pilha) == 1:
                raise ErroPrograma('Há um Fim do laço sem Repetir.')
            corpo = pilha.pop(); n = contagens.pop()
            if not corpo: raise ErroPrograma('Adicione comandos dentro do laço.')
            if len(pilha[-1]) + len(corpo)*n > LIMITE:
                raise ErroPrograma('Programa muito longo. Reduza as repetições.')
            pilha[-1].extend(corpo*n)
        elif acao in ACOES:
            pilha[-1].append((acao,i))
            if len(pilha[-1]) > LIMITE: raise ErroPrograma('Programa muito longo.')
        else:
            raise ErroPrograma('Comando desconhecido.')
    if len(pilha) != 1: raise ErroPrograma('Falta fechar um laço com Fim do laço.')
    if not pilha[0]: raise ErroPrograma('Adicione pelo menos um comando.')
    return pilha[0]


class Mundo:
    def __init__(self, fase):
        self.fase = fase
        self.pos = fase.inicio
        self.direcao = 0
        self.estoque = fase.estoque
        self.recursos = dict(fase.recursos)
        self.blocos = set()
        self.passos = 0

    @property
    def progresso(self): return len(self.blocos & self.fase.alvos)

    @property
    def concluido(self): return self.fase.alvos <= self.blocos

    def agir(self, acao):
        x,y = self.pos
        if acao == 'avancar':
            dx,dy = DIRECOES[self.direcao]; p = (x+dx,y+dy)
            if not (0 <= p[0] < COLUNAS and 0 <= p[1] < LINHAS) or p in self.fase.obstaculos:
                return False, 'Caminho bloqueado! Revise a direção do robô.'
            self.pos = p
        elif acao == 'esquerda': self.direcao = (self.direcao-1)%4
        elif acao == 'direita': self.direcao = (self.direcao+1)%4
        elif acao == 'coletar':
            if self.pos not in self.recursos: return False, 'Não há cristal nesta célula.'
            self.estoque += self.recursos.pop(self.pos)
        elif acao == 'construir':
            if self.pos in self.blocos: return False, 'Já existe um bloco aqui.'
            if self.pos in self.recursos: return False, 'Colete o cristal antes de construir.'
            if self.estoque <= 0: return False, 'Mochila vazia. Colete cristais primeiro.'
            self.estoque -= 1; self.blocos.add(self.pos)
        else: return False, 'Comando desconhecido.'
        self.passos += 1
        return True, ACOES[acao] + ' — OK'


class Execucao:
    def __init__(self, fase, programa):
        self.acoes = compilar(programa)
        self.mundo = Mundo(fase)
        self.indice = 0
        self.origem = None
        self.estado = 'pronto'
        self.mensagem = 'Programa pronto.'

    def passo(self):
        if self.estado in ('erro','fim','vitoria'): return
        acao, self.origem = self.acoes[self.indice]
        ok, self.mensagem = self.mundo.agir(acao)
        self.indice += 1
        if not ok: self.estado = 'erro'
        elif self.indice == len(self.acoes):
            self.estado = 'vitoria' if self.mundo.concluido else 'fim'
            self.mensagem = 'Missão cumprida!' if self.mundo.concluido else 'Programa terminou. Ainda faltam blocos.'
        else: self.estado = 'executando'
