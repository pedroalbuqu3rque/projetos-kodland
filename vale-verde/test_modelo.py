import unittest
from modelo import Mundo

class TestMundo(unittest.TestCase):
    def setUp(self): self.m = Mundo()
    def test_limite(self):
        self.m.jogador=(0,0)
        self.assertFalse(self.m.mover(-1,0))
        self.assertFalse(self.m.mover(1,1))
        self.assertTrue(self.m.mover(1,0))
    def test_colisao_e_coleta(self):
        self.m.jogador=(3,3)
        self.assertFalse(self.m.mover(0,-1))
        self.assertTrue(self.m.coletar((3,2)))
        self.assertEqual(self.m.inventario['madeira'],3)
        self.assertNotIn((3,2), self.m.blocos)
        self.assertTrue(self.m.mover(0,-1))
    def test_coleta_distante(self):
        self.assertFalse(self.m.coletar((3,2)))
        self.assertEqual(self.m.inventario['madeira'],0)
    def test_construir_e_recuperar(self):
        alvo=(14,5); self.m.jogador=(14,4)
        self.assertFalse(self.m.colocar(alvo))
        self.m.inventario['madeira']=2
        self.assertTrue(self.m.colocar(alvo))
        self.assertEqual(self.m.progresso,1)
        self.assertEqual(self.m.inventario['madeira'],1)
        self.assertFalse(self.m.colocar(alvo))
        self.assertTrue(self.m.coletar(alvo))
        self.assertEqual(self.m.progresso,0)
        self.assertEqual(self.m.inventario['madeira'],2)
    def test_material_errado(self):
        self.m.jogador=(13,4); self.m.inventario['madeira']=1
        self.assertTrue(self.m.colocar((13,5)))
        self.assertEqual(self.m.progresso,0)
    def test_vitoria(self):
        self.assertEqual(len(self.m.alvos),11)
        self.m.blocos.update(self.m.alvos)
        self.assertTrue(self.m.concluido)
        self.m.blocos[(13,6)]='madeira'
        self.assertFalse(self.m.concluido)
    def test_recursos_suficientes(self):
        for tipo, recurso, quantidade in [('arvore','madeira',3),('rocha','pedra',2)]:
            total=sum(b==tipo for b in self.m.blocos.values())*quantidade
            necessario=sum(b==recurso for b in self.m.alvos.values())
            self.assertGreaterEqual(total,necessario)

    def test_contadores_e_materiais(self):
        self.m.jogador=(3,3)
        self.assertTrue(self.m.coletar((3,2)))
        self.assertEqual(self.m.recursos_coletados,3)
        self.assertTrue(self.m.colocar((3,2)))
        self.assertTrue(self.m.coletar((3,2)))
        self.assertEqual(self.m.recursos_coletados,3)
        self.assertEqual(self.m.blocos_colocados,1)
        self.assertTrue(self.m.mover(0,-1))
        self.assertEqual(self.m.passos,1)
        self.assertEqual(self.m.faltam('madeira'),7)
        self.assertEqual(self.m.faltam('pedra'),4)

    def test_partida_completa(self):
        from collections import deque
        m=self.m
        # Busca um caminho real até uma célula adjacente ao alvo.
        def chegar(alvo):
            fila=deque([(m.jogador, [])]); visitados={m.jogador}
            while fila:
                pos, caminho=fila.popleft()
                if abs(pos[0]-alvo[0])+abs(pos[1]-alvo[1])==1:
                    for dx,dy in caminho: self.assertTrue(m.mover(dx,dy))
                    return
                for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                    p=(pos[0]+dx,pos[1]+dy)
                    if m.dentro(p) and p not in m.blocos and p not in visitados:
                        visitados.add(p); fila.append((p,caminho+[(dx,dy)]))
            self.fail(f'Alvo inacessível: {alvo}')
        for alvo in ((3,2),(6,3),(4,8),(7,6),(10,8)):
            chegar(alvo); self.assertTrue(m.coletar(alvo))
        for alvo,mat in m.alvos.items():
            chegar(alvo); m.selecionado=mat; self.assertTrue(m.colocar(alvo))
        self.assertTrue(m.concluido)
        self.assertEqual(m.blocos_colocados,11)
        self.assertEqual(m.recursos_coletados,13)
        self.assertGreater(m.passos,0)
        self.assertEqual(m.faltam('madeira'),0)
        self.assertEqual(m.faltam('pedra'),0)

if __name__=='__main__': unittest.main()
