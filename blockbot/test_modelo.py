import unittest
from modelo import *

def p(*itens): return [(x,0) if isinstance(x,str) else x for x in itens]

def executar(fase, programa):
    e=Execucao(FASES[fase],programa)
    while e.estado not in ('erro','fim','vitoria'): e.passo()
    return e

class Testes(unittest.TestCase):
    def test_fase1(self):
        self.assertEqual(executar(0,p('avancar','construir','avancar','construir','avancar','construir')).estado,'vitoria')
    def test_fase2(self):
        e=executar(1,p(('repetir',3),'avancar','coletar','fim','direita','avancar','avancar','direita','construir','avancar','construir','avancar','construir'))
        self.assertEqual(e.estado,'vitoria'); self.assertEqual(e.mundo.estoque,0)
    def test_fase3(self):
        self.assertEqual(executar(2,p(('repetir',6),'avancar','construir','fim')).estado,'vitoria')
    def test_fase4(self):
        e=executar(3,p('esquerda','avancar','direita','avancar','avancar','coletar','avancar','coletar','avancar','avancar','direita','avancar','construir','esquerda','avancar','construir'))
        self.assertEqual(e.estado,'vitoria')
    def test_fase5(self):
        e=executar(4,p(('repetir',4),('repetir',3),'construir','avancar','fim','direita','fim'))
        self.assertEqual(e.estado,'vitoria'); self.assertEqual(e.mundo.progresso,12)
    def test_laco_incompleto(self):
        with self.assertRaises(ErroPrograma): compilar(p(('repetir',3),'avancar'))
    def test_fim_sem_inicio(self):
        with self.assertRaises(ErroPrograma): compilar(p('fim'))
    def test_laco_vazio(self):
        with self.assertRaises(ErroPrograma): compilar(p(('repetir',2),'fim'))
    def test_limite(self):
        with self.assertRaises(ErroPrograma): compilar(p(('repetir',9),('repetir',9),('repetir',9),'avancar','fim','fim','fim'))
    def test_obstaculo(self): self.assertEqual(executar(3,p('avancar','avancar')).estado,'erro')
    def test_sem_recursos(self): self.assertEqual(executar(1,p('construir')).estado,'erro')
    def test_incompleto(self): self.assertEqual(executar(0,p('avancar')).estado,'fim')
    def test_indice_laco(self): self.assertEqual(compilar(p(('repetir',2),'avancar','fim')),[('avancar',1),('avancar',1)])

if __name__=='__main__': unittest.main()
