"""Vale Verde — interface, animações e eventos."""
import math
import random
import pygame as pg
from modelo import Mundo, LARGURA, ALTURA, ENTRADA

W, H, T = 1280, 800, 48
OX, OY, PX = 24, 92, 1000
BG, PANEL, INK, MUTED, GOLD = '#182721', '#22372e', '#f5f0dc', '#adbfad', '#f5ca78'
GREEN, RED = '#9cdb91', '#f2a28a'


def sprite(tipo):
    """Sprites originais, desenhados em uma grade de 16 pixels."""
    s = pg.Surface((16, 16), pg.SRCALPHA)
    def r(c, x, y, w, h):
        pg.draw.rect(s, c, (x, y, w, h))
    if tipo == 'arvore':
        r('#456039', 3, 13, 11, 2); r('#68452e', 7, 9, 4, 6)
        r('#a47843', 7, 10, 2, 4); r('#254b34', 1, 4, 14, 8)
        r('#254b34', 4, 1, 9, 13); r('#376e42', 2, 4, 12, 6)
        r('#4a8b4e', 4, 2, 8, 8); r('#70a75b', 5, 3, 5, 3)
        r('#8bc16b', 5, 3, 2, 2); r('#2e5c38', 9, 9, 4, 3)
        r('#5a9b54', 3, 7, 3, 2)
    elif tipo == 'rocha':
        r('#456039', 2, 13, 13, 2); r('#414e4c', 2, 6, 12, 8)
        r('#414e4c', 5, 3, 7, 3); r('#71817b', 3, 6, 10, 6)
        r('#aab6aa', 5, 4, 6, 5); r('#c0cbb8', 5, 4, 4, 2)
        r('#53635f', 9, 9, 4, 3); r('#8f9b90', 3, 8, 3, 3)
    elif tipo == 'madeira':
        r('#4e392b', 1, 1, 14, 14); r('#a87345', 2, 2, 12, 11)
        for y in (2, 6, 10):
            r('#c79156', 2, y, 12, 3); r('#e0ad68', 2, y, 12, 1)
        r('#8e5c39', 7, 3, 1, 2); r('#8e5c39', 10, 7, 1, 2)
        r('#8e5c39', 5, 11, 1, 2)
    elif tipo == 'pedra':
        r('#424e4c', 1, 1, 14, 14); r('#7e9089', 2, 2, 12, 11)
        for y in (2, 6, 10):
            r('#a9b7ad', 2, y, 12, 3); r('#c6cfc0', 2, y, 12, 1)
        for x,y in ((6,3),(10,7),(5,11)): r('#687872', x,y,1,2)
    return pg.transform.scale(s, (T,T))


def marca():
    """Emblema pixel art: sol nascente entre duas colinas do vale."""
    desenho = (
        '................',
        '..BBBBBBBBBBBB..',
        '.BssssssssssssB.',
        '.BssssssssssssB.',
        '.BsssssooossssB.',
        '.BssssoOOOosssB.',
        '.BggssoOOOossgB.',
        '.BgGggsooosggGB.',
        '.BGGGggssggGGGB.',
        '.BGGGGggggGGGGB.',
        '.BHHGGGggGGHHHB.',
        '.BHHHGGGGGHHHHB.',
        '.BHHHhGGGhHHHHB.',
        '.BhhhhhhhhhhhhB.',
        '..BBBBBBBBBBBB..',
        '................',
    )
    cores = {'B':'#56795b', 's':'#263f35', 'o':'#d4a55c', 'O':'#f5ca78',
             'g':'#355c42', 'G':'#729b62', 'H':'#416e49', 'h':'#294c37'}
    superficie = pg.Surface((16, 16), pg.SRCALPHA)
    for y, linha in enumerate(desenho):
        for x, pixel in enumerate(linha):
            if pixel in cores:
                superficie.set_at((x, y), cores[pixel])
    return superficie


class Jogo:
    def __init__(self):
        pg.init()
        self.janela = pg.display.set_mode((W,H), pg.RESIZABLE)
        pg.display.set_caption('Vale Verde')
        self.marca = marca()
        self.marcas = {n: pg.transform.scale(self.marca, (n, n)) for n in (32, 48, 64)}
        pg.display.set_icon(self.marcas[32])
        self.tela = pg.Surface((W,H))
        self.clock = pg.time.Clock()
        self.fontes = {(n,b):pg.font.SysFont('segoeui,arial,dejavusans',n,bold=b)
                       for n in (12,14,16,18,20,24,28,34,44,56) for b in (False,True)}
        self.sprites = {t:sprite(t) for t in ('arvore','rocha','madeira','pedra')}
        self.terreno = self.criar_terreno()
        self.estado = 'menu'
        self.rodando = True
        self.novo()

    def novo(self):
        self.mundo = Mundo()
        self.visual = [float(v) for v in self.mundo.jogador]
        self.direcao = (0,1)
        self.particulas = []
        self.flutuantes = []
        self.tempo = 0.0
        self.espera = 0.0
        self.feedback = 0.0
        self.cor_feedback = GOLD

    def texto(self, s, x,y,n=16,c=INK,b=False,centro=False):
        img = self.fontes[n,b].render(str(s),True,c)
        self.tela.blit(img, (x-img.get_width()/2 if centro else x,y))

    def logotipo(self, x, y, tamanho=34, centro=False):
        """Nome em duas cores, alinhado pela altura real da fonte."""
        fonte = self.fontes[tamanho, True]
        vale = fonte.render('Vale ', True, INK)
        verde = fonte.render('Verde', True, GREEN)
        largura = vale.get_width() + verde.get_width()
        esquerda = round(x - largura / 2) if centro else x
        topo = round(y - vale.get_height() / 2)
        self.tela.blit(vale, (esquerda, topo))
        self.tela.blit(verde, (esquerda + vale.get_width(), topo))

    def rect(self,c,box,r=0,linha=0):
        pg.draw.rect(self.tela,c,box,linha,border_radius=r)

    def criar_terreno(self):
        s = pg.Surface((LARGURA*T,ALTURA*T))
        rng = random.Random(48)
        for y in range(ALTURA):
            for x in range(LARGURA):
                px,py=x*T,y*T
                path = (y==6 and 2<=x<=13) or (14<=x<=15 and 6<=y<=7)
                cor = rng.choice(('#678c50','#6b9053','#64884e','#698e51')) if not path else rng.choice(('#a69a68','#a29969','#ada174'))
                pg.draw.rect(s,cor,(px,py,T,T))
                for _ in range(7):
                    a,b=rng.randrange(2,44,3),rng.randrange(2,44,3)
                    c=rng.choice(('#789e5c','#587d45','#759658')) if not path else rng.choice(('#b6ab7b','#958e60'))
                    pg.draw.rect(s,c,(px+a,py+b,rng.choice((3,6)),3))
                if not path and rng.random()<.23:
                    a,b=px+rng.randrange(8,36),py+rng.randrange(8,36)
                    pg.draw.rect(s,'#4c713f',(a,b,3,8)); pg.draw.rect(s,'#80a95e',(a-3,b+3,9,3))
                    if rng.random()<.4: pg.draw.rect(s,rng.choice(('#f1d17b','#e9e0c0')),(a-2,b-3,7,5))
        return s

    def viewport(self):
        w,h=self.janela.get_size(); scale=min(w/W,h/H)
        a,b=max(1,int(W*scale)),max(1,int(H*scale))
        return ((w-a)//2,(h-b)//2,a,b)

    def mouse(self, pos):
        x,y,w,h=self.viewport()
        return ((pos[0]-x)*W/w,(pos[1]-y)*H/h)

    def celula(self,pos):
        return (int((pos[0]-OX)//T),int((pos[1]-OY)//T))

    def botao(self,box,label,primario=False):
        hover=pg.Rect(box).collidepoint(self.mouse(pg.mouse.get_pos()))
        cor=('#ffe1a1' if hover else GOLD) if primario else ('#405849' if hover else '#30463a')
        self.rect(cor,box,8)
        self.texto(label,box[0]+box[2]/2,box[1]+(box[3]-24)/2,20,BG if primario else INK,True,True)

    def efeito(self,pos,cor,label):
        x,y=OX+(pos[0]+.5)*T,OY+(pos[1]+.5)*T
        for _ in range(12):
            self.particulas.append([x,y,random.uniform(-80,80),random.uniform(-120,-30),.55,cor])
        self.flutuantes.append([x,y-12,label,1.0,cor])

    def acao(self,pos,botao):
        m=self.mundo
        if not m.dentro(pos): return
        if botao==1:
            antes=sum(m.inventario.values())
            ok=m.coletar(pos)
            if ok: self.efeito(pos,GOLD,f'+{sum(m.inventario.values())-antes}')
        else:
            ok=m.colocar(pos)
            if ok: self.efeito(pos,GREEN,'+1 bloco' if pos in m.alvos and m.blocos[pos]==m.alvos[pos] else 'Construído')
        self.feedback=2.5
        self.cor_feedback=GREEN if ok else RED
        if m.concluido: self.estado='vitoria'

    def mover(self,dx,dy):
        self.direcao=(dx,dy)
        self.mundo.mover(dx,dy)
        self.espera=.145

    def eventos(self):
        moves={pg.K_w:(0,-1),pg.K_UP:(0,-1),pg.K_s:(0,1),pg.K_DOWN:(0,1),pg.K_a:(-1,0),pg.K_LEFT:(-1,0),pg.K_d:(1,0),pg.K_RIGHT:(1,0)}
        for e in pg.event.get():
            if e.type==pg.QUIT: self.rodando=False
            elif e.type==pg.VIDEORESIZE:
                self.janela=pg.display.set_mode((max(480,e.w),max(320,e.h)),pg.RESIZABLE)
            elif e.type==pg.KEYDOWN:
                if e.key==pg.K_ESCAPE:
                    if self.estado=='jogo': self.estado='pausa'
                    elif self.estado=='pausa': self.estado='jogo'
                    elif self.estado=='vitoria': self.estado='menu'
                    else: self.rodando=False
                elif self.estado=='menu' and e.key==pg.K_RETURN: self.novo(); self.estado='jogo'
                elif self.estado=='pausa' and e.key==pg.K_RETURN: self.estado='jogo'
                elif self.estado=='vitoria' and e.key in (pg.K_RETURN,pg.K_r): self.novo(); self.estado='jogo'
                elif self.estado=='jogo':
                    if e.key in moves: self.mover(*moves[e.key])
                    elif e.key in (pg.K_1,pg.K_2): self.mundo.selecionado='madeira' if e.key==pg.K_1 else 'pedra'
                    elif e.key==pg.K_r: self.estado='pausa'
            elif e.type==pg.MOUSEBUTTONDOWN:
                p=self.mouse(e.pos)
                if self.estado=='menu' and e.button==1:
                    if pg.Rect(480,484,320,54).collidepoint(p): self.novo(); self.estado='jogo'
                    elif pg.Rect(480,550,320,46).collidepoint(p): self.rodando=False
                elif self.estado=='pausa' and e.button==1:
                    if pg.Rect(480,350,320,52).collidepoint(p): self.estado='jogo'
                    elif pg.Rect(480,414,320,52).collidepoint(p): self.novo(); self.estado='jogo'
                    elif pg.Rect(480,478,320,52).collidepoint(p): self.estado='menu'
                elif self.estado=='vitoria' and e.button==1:
                    if pg.Rect(480,500,320,52).collidepoint(p): self.novo(); self.estado='jogo'
                    elif pg.Rect(480,562,320,46).collidepoint(p): self.estado='menu'
                elif self.estado=='jogo':
                    if e.button==1 and pg.Rect(1148,25,108,40).collidepoint(p): self.estado='pausa'
                    elif e.button==1 and pg.Rect(PX+12,158,232,56).collidepoint(p): self.mundo.selecionado='madeira'
                    elif e.button==1 and pg.Rect(PX+12,222,232,56).collidepoint(p): self.mundo.selecionado='pedra'
                    elif e.button in (1,3): self.acao(self.celula(p),e.button)
                    elif e.button in (4,5): self.mundo.selecionado='pedra' if self.mundo.selecionado=='madeira' else 'madeira'
        return moves

    def atualizar(self,dt,moves):
        if self.estado!='jogo': return
        self.tempo+=dt; self.espera-=dt; self.feedback=max(0,self.feedback-dt)
        if self.espera<=0:
            keys=pg.key.get_pressed()
            for key,move in moves.items():
                if keys[key]: self.mover(*move); break
        for i,v in enumerate(self.mundo.jogador):
            self.visual[i]+=(v-self.visual[i])*min(1,dt*17)
            if abs(v-self.visual[i])<.01: self.visual[i]=float(v)
        for p in self.particulas:
            p[0]+=p[2]*dt; p[1]+=p[3]*dt; p[3]+=220*dt; p[4]-=dt
        self.particulas=[p for p in self.particulas if p[4]>0]
        for f in self.flutuantes: f[1]-=dt*32; f[3]-=dt
        self.flutuantes=[f for f in self.flutuantes if f[3]>0]

    def personagem(self):
        x,y=[round(o+v*T) for o,v in zip((OX,OY),self.visual)]
        andando=any(abs(a-b)>.04 for a,b in zip(self.visual,self.mundo.jogador))
        passo=int(math.sin(self.tempo*30)*3) if andando else 0
        def r(c,a,b,w,h): self.rect(c,(x+a*3,y+b*3,w*3,h*3))
        pg.draw.ellipse(self.tela,'#4b633b',(x+7,y+38,34,8))
        r('#253d57',5,11+passo/3,3,3); r('#253d57',9,11-passo/3,3,3)
        r('#26332e',5,14+passo/3,3,1); r('#26332e',9,14-passo/3,3,1)
        r('#266e73',4,7,9,5); r('#54a8a4',5,7,7,3)
        r('#c48e65',3,8,2,4); r('#c48e65',12,8,2,4)
        r('#68452f',4,1,9,6); r('#d9a67a',5,3,7,4)
        r('#9c6849',5,6,7,1); r('#503728',4,1,9,2)
        if self.direcao!=(0,-1):
            r('#25332e',6,4,1,1); r('#25332e',10,4,1,1)
        else: r('#68452f',5,3,7,4)

    def desenhar_mapa(self):
        m=self.mundo; self.tela.blit(self.terreno,(OX,OY))
        for pos,material in m.alvos.items():
            x,y=OX+pos[0]*T,OY+pos[1]*T
            if pos not in m.blocos:
                c=GOLD if material=='madeira' else '#e0e9dc'
                self.rect(c,(x+4,y+4,T-8,T-8),4,2)
                self.texto('M' if material=='madeira' else 'P',x+T/2,y+12,18,c,True,True)
        x,y=OX+ENTRADA[0]*T,OY+ENTRADA[1]*T
        self.rect('#d1dcb1',(x+4,y+4,T-8,T-8),3,1)
        self.texto('ENT',x+T/2,y+16,12,INK,True,True)
        for (cx,cy),tipo in m.blocos.items():
            x,y=OX+cx*T,OY+cy*T
            self.tela.blit(self.sprites[tipo],(x,y))
            if (cx,cy) in m.alvos and tipo!=m.alvos[cx,cy]: self.rect(RED,(x+2,y+2,T-4,T-4),3,2)
            elif (cx,cy)==ENTRADA: self.rect(RED,(x+2,y+2,T-4,T-4),3,2)
        self.personagem()
        if self.estado=='jogo':
            pos=self.celula(self.mouse(pg.mouse.get_pos()))
            if m.dentro(pos):
                x,y=OX+pos[0]*T,OY+pos[1]*T
                c=INK if m.perto(pos) else '#8da481'
                self.rect(c,(x+1,y+1,T-2,T-2),3,2)
        for x,y,_,_,life,c in self.particulas: self.rect(c,(int(x),int(y),4,4))
        for x,y,label,life,c in self.flutuantes: self.texto(label,x,y,14,c,True,True)
        self.rect('#8fa17a',(OX-1,OY-1,LARGURA*T+2,ALTURA*T+2),0,1)

    def painel(self):
        m=self.mundo
        self.rect(PANEL,(PX,OY,256,624),10)
        self.texto('MOCHILA',PX+14,OY+15,18,INK,True)
        self.texto('Selecione um material',PX+14,OY+39,14,MUTED)
        for i,mat in enumerate(('madeira','pedra')):
            y=158+i*64; selected=m.selecionado==mat
            self.rect('#3b5142' if selected else '#2d4438',(PX+12,y,232,56),6)
            if selected: self.rect(GOLD,(PX+12,y,232,56),6,2)
            self.tela.blit(pg.transform.scale(self.sprites[mat],(38,38)),(PX+20,y+9))
            self.texto(mat.title(),PX+66,y+7,16,INK,True)
            self.texto(f'{m.inventario[mat]} na mochila',PX+66,y+29,14,MUTED)
            self.texto(str(i+1),PX+221,y+17,18,GOLD if selected else MUTED,True,True)
        self.rect('#405549',(PX+14,296,228,1))
        self.texto('MISSÃO 01',PX+14,309,14,GOLD,True)
        self.texto('Construa um abrigo',PX+14,331,20,INK,True)
        self.texto(f'{m.progresso} de {len(m.alvos)} blocos',PX+14,364,16)
        self.rect('#14251e',(PX+14,391,228,10),5)
        if m.progresso: self.rect(GREEN,(PX+14,391,round(228*m.progresso/len(m.alvos)),10),5)
        self.texto(f'M  Madeira: faltam {m.faltam("madeira")}',PX+14,413,14,GOLD)
        self.texto(f'P   Pedra: faltam {m.faltam("pedra")}',PX+14,437,14,'#dbe4d9')
        self.texto('Mantenha a entrada livre.',PX+14,461,14,MUTED)
        self.rect('#405549',(PX+14,494,228,1))
        self.texto('COMO JOGAR',PX+14,508,16,INK,True)
        for i,(key,desc) in enumerate((('WASD','ou setas: mover'),('ESQ.','coletar blocos'),('DIR.','construir'),('1 / 2','trocar material'),('ESC','pausar'))):
            y=537+i*31
            self.rect('#344a3c',(PX+14,y,61,24),4)
            self.texto(key,PX+44,y+3,12,GOLD,True,True)
            self.texto(desc,PX+84,y+3,14,MUTED)

    def hud(self):
        self.tela.fill(BG)
        self.tela.blit(self.marcas[48], (24, 21))
        self.logotipo(82, 45, 34)
        self.texto('01  /  MISSÃO ABRIGO',720,34,18,GOLD,True)
        self.rect('#314639',(1148,25,108,40),7)
        self.texto('Pausar',1202,34,16,INK,True,True)
        self.desenhar_mapa(); self.painel()
        m=self.mundo
        self.rect(PANEL,(24,732,1232,48),8)
        if self.feedback>0: s=m.mensagem; c=self.cor_feedback
        elif m.recursos_coletados==0: s='DICA  •  Chegue ao lado de uma árvore e clique nela para coletar madeira.'; c=GOLD
        elif any(m.inventario[k]<m.faltam(k) for k in m.inventario): s='DICA  •  Reúna madeira e pedra. Veja na mochila o que falta para a missão.'; c=MUTED
        elif m.progresso<len(m.alvos): s='DICA  •  Use M para identificar madeira e P para pedra na planta. Clique direito para construir.'; c=MUTED
        else: s='DICA  •  Remova o bloco que está fechando a entrada.'; c=GOLD
        self.texto(s,40,745,16,c)

    def overlay(self):
        shade=pg.Surface((W,H),pg.SRCALPHA); shade.fill((12,22,17,180)); self.tela.blit(shade,(0,0))
        self.rect('#1b3026',(370,164,540,476),16)
        self.rect('#49654f',(370,164,540,476),16,1)
        if self.estado=='menu':
            self.tela.blit(self.marcas[64], (608, 193))
            self.logotipo(640, 292, 56, centro=True)
            for i,tipo in enumerate(('arvore','madeira','pedra','rocha')):
                self.tela.blit(self.sprites[tipo],(532+i*56,350))
            self.texto('Explore o mapa, reúna recursos',640,414,18,INK,False,True)
            self.texto('e construa seu primeiro abrigo.',640,440,18,INK,False,True)
            self.botao((480,484,320,54),'Começar aventura',True)
            self.botao((480,550,320,46),'Sair')
        elif self.estado=='pausa':
            self.texto('JOGO PAUSADO',640,217,34,INK,True,True)
            self.texto('Seu progresso permanece nesta partida.',640,274,16,MUTED,False,True)
            self.botao((480,350,320,52),'Continuar',True)
            self.botao((480,414,320,52),'Reiniciar partida')
            self.botao((480,478,320,52),'Voltar ao menu')
        else:
            self.texto('MISSÃO CUMPRIDA',640,207,34,GOLD,True,True)
            self.texto('Seu abrigo está pronto!',640,254,24,INK,True,True)
            self.texto('Você combinou recursos, lógica e criatividade.',640,293,16,MUTED,False,True)
            m=self.mundo
            for i,(valor,label) in enumerate(((m.recursos_coletados,'Recursos'),(m.passos,'Passos'),(m.blocos_colocados,'Construções'))):
                x=400+i*164
                self.rect('#2d4738',(x,345,152,94),8)
                self.texto(valor,x+76,360,34,GREEN,True,True)
                self.texto(label,x+76,405,14,MUTED,False,True)
            self.texto(f'Tempo de jogo: {int(self.tempo)//60:02d}:{int(self.tempo)%60:02d}',640,460,16,MUTED,False,True)
            self.botao((480,500,320,52),'Jogar novamente',True)
            self.botao((480,562,320,46),'Voltar ao menu')

    def rodar(self):
        while self.rodando:
            dt=min(self.clock.tick(60)/1000,.05)
            moves=self.eventos(); self.atualizar(dt,moves)
            self.hud()
            if self.estado!='jogo': self.overlay()
            x,y,w,h=self.viewport(); self.janela.fill('#101c17')
            self.janela.blit(pg.transform.scale(self.tela,(w,h)),(x,y))
            pg.display.flip()
        pg.quit()

if __name__=='__main__':
    Jogo().rodar()
