"""BlockBot — interface de programação visual em Pygame."""
import math
import random
import pygame as pg
from modelo import FASES, Mundo, Execucao, ErroPrograma, ACOES, DIRECOES, compilar

W,H=1280,800
T=61; GX,GY=48,198
BG='#101d24'; PANEL='#192b33'; LINE='#314950'; INK='#f0f1de'; MUTED='#a1b7b9'
TEAL='#94dfca'; GOLD='#f2cc7b'; RED='#f7a995'; BLUE='#b0caee'
COLORS={'avancar':TEAL,'esquerda':BLUE,'direita':BLUE,'coletar':GOLD,'construir':'#e6ab85','repetir':'#c7b7ee','fim':'#c7b7ee'}
LABELS={**ACOES,'repetir':'Repetir','fim':'Fim do laço'}

class Jogo:
    def __init__(self):
        pg.init(); self.window=pg.display.set_mode((W,H),pg.RESIZABLE); pg.display.set_caption('BlockBot')
        self.screen=pg.Surface((W,H)); self.clock=pg.time.Clock()
        self.fonts={(s,b):pg.font.SysFont('segoeui,arial,dejavusans',s,bold=b) for s in (12,14,15,16,18,20,22,25,32,40) for b in (False,True)}
        self.terrain=self.make_terrain(); self.level=0; self.solved=set(); self.programs={}; self.speed=0; self.repeat=3; self.running=True
        self.buttons=[]; self.scroll=0; self.show_hint=False; self.select_level(0)
        icon=pg.Surface((32,32),pg.SRCALPHA); self.robot(icon,16,16,0,0,0.48); pg.display.set_icon(icon)
    def select_level(self,i):
        if hasattr(self,'program'): self.programs[self.level]=self.program[:]
        self.level=i; self.program=self.programs.get(i,[])[:]; self.scroll=0; self.show_hint=False; self.reset(); self.message='Monte a sequência de comandos para começar.'
    def reset(self):
        self.show_hint=False
        self.execution=None; self.world=Mundo(FASES[self.level]); self.auto=False; self.acc=0; self.active=None
        self.visual=list(self.world.pos); self.message='Robô na posição inicial. Seu código foi mantido.'; self.msgcolor=MUTED
    def edit(self):
        if self.auto: return False
        self.show_hint=False
        if self.execution: self.reset()
        return True
    def add(self,action):
        if not self.edit(): return
        if len(self.program)>=100: self.message='Limite de 100 blocos de código.'; self.msgcolor=RED; return
        self.program.append((action,self.repeat if action=='repetir' else 0)); self.scroll=max(0,len(self.program)-6)
        self.message='Comando adicionado. Você pode editar a ordem antes de executar.'; self.msgcolor=MUTED
    def undo(self):
        if self.edit() and self.program:
            self.program.pop(); self.scroll=min(self.scroll,max(0,len(self.program)-6))
            self.message='Último comando removido.'; self.msgcolor=MUTED
    def clear(self):
        if self.edit():
            self.program.clear(); self.scroll=0
            self.message='Código limpo. Monte uma nova sequência.'; self.msgcolor=MUTED
    def delete(self,i):
        if self.edit() and 0<=i<len(self.program):
            self.program.pop(i); self.scroll=min(self.scroll,max(0,len(self.program)-6))
            self.message='Comando removido.'; self.msgcolor=MUTED
    def move_command(self,i,d):
        j=i+d
        if not (0<=i<len(self.program) and 0<=j<len(self.program)): return
        if not self.edit(): return
        self.program[i],self.program[j]=self.program[j],self.program[i]
        self.scroll=max(0,min(self.scroll,j))
        if j>=self.scroll+6: self.scroll=j-5
        self.message='Ordem dos comandos atualizada.'; self.msgcolor=MUTED
    def toggle_hint(self): self.show_hint=not self.show_hint
    def change_repeat(self,d): self.repeat=max(2,min(9,self.repeat+d))
    def adjust_loop(self,i,d):
        if not self.edit(): return
        a,n=self.program[i]; self.program[i]=(a,max(2,min(9,n+d)))
        self.message='Quantidade de repetições atualizada.'; self.msgcolor=MUTED
    def prepare(self):
        self.show_hint=False
        self.active=None
        try: self.execution=Execucao(FASES[self.level],self.program)
        except ErroPrograma as e: self.message=str(e); self.msgcolor=RED; self.execution=None; return False
        self.world=self.execution.mundo; self.visual=list(self.world.pos); self.active=None; self.acc=0; return True
    def run(self):
        if not self.program: return
        if self.auto: self.auto=False; self.message='Pausado. Continue quando quiser.'; self.msgcolor=MUTED; return
        if self.execution is None or self.execution.estado in ('erro','fim','vitoria'):
            if not self.prepare(): return
        self.auto=True; self.acc=1; self.message='Executando seu programa...'; self.msgcolor=TEAL
    def step(self):
        if self.auto or not self.program: return
        if self.execution is None or self.execution.estado in ('erro','fim','vitoria'):
            if not self.prepare(): return
        self.advance()
    def advance(self):
        e=self.execution
        if e is None: return
        self.show_hint=False
        e.passo(); self.active=e.origem; self.message=e.mensagem; self.msgcolor=TEAL
        if self.active is not None:
            if self.active<self.scroll: self.scroll=self.active
            elif self.active>=self.scroll+6: self.scroll=self.active-5
        if e.estado in ('erro','fim','vitoria'):
            self.auto=False
            if e.estado=='vitoria': self.solved.add(self.level); self.msgcolor=TEAL
            elif e.estado=='erro': self.msgcolor=RED
            else: self.msgcolor=GOLD
    def view(self):
        w,h=self.window.get_size(); s=min(w/W,h/H); a,b=max(1,int(W*s)),max(1,int(H*s)); return ((w-a)//2,(h-b)//2,a,b)
    def mouse(self,pos):
        x,y,w,h=self.view(); return ((pos[0]-x)*W/w,(pos[1]-y)*H/h)
    def rect(self,c,r,radius=0,width=0): pg.draw.rect(self.screen,c,r,width,border_radius=radius)
    def text(self,s,x,y,size=16,color=INK,bold=False,center=False):
        img=self.fonts[size,bold].render(str(s),True,color); self.screen.blit(img,(round(x-img.get_width()/2 if center else x),round(y)))
    def button(self,r,label,callback,primary=False,disabled=False,size=16,accent=None):
        hover=pg.Rect(r).collidepoint(self.mouse(pg.mouse.get_pos())) and not disabled
        fill=(TEAL if not hover else '#b8f1dc') if primary else ('#324950' if hover else '#253c45')
        if disabled: fill='#203239'
        self.rect(fill,r,7)
        if not primary: self.rect('#354c54' if hover else '#2c424a',r,7,1)
        self.text(label,r[0]+r[2]/2,r[1]+(r[3]-self.fonts[size,True].get_height())/2,size,BG if primary and not disabled else (MUTED if disabled else accent or INK),True,True)
        if not disabled: self.buttons.append((pg.Rect(r),callback))
    def make_terrain(self):
        s=pg.Surface((T*10,T*8)); rng=random.Random(21)
        for y in range(8):
            for x in range(10):
                px,py=x*T,y*T
                pg.draw.rect(s,rng.choice(('#395b50','#3d6053','#406455','#3b5e51')),(px,py,T,T))
                for _ in range(6):
                    a,b=rng.randrange(3,56,4),rng.randrange(3,56,4)
                    pg.draw.rect(s,rng.choice(('#4b7160','#315247','#547765')),(px+a,py+b,rng.choice((3,5,8)),3))
                pg.draw.rect(s,'#527467',(px,py,T,T),1)
        return s
    def robot(self,s,cx,cy,direction,t,scale=1):
        # Pixel art desenhada por código; a seta superior indica a direção.
        def r(c,x,y,w,h): pg.draw.rect(s,c,(round(cx+x*scale),round(cy+y*scale),max(1,round(w*scale)),max(1,round(h*scale))))
        dy=round(math.sin(t*5)*1.5) if t else 0
        r('#253d36',-20,20,40,6)
        r('#182e37',-19,8,12,14); r('#182e37',7,8,12,14)
        r('#668b8a',-17,10,8,9); r('#668b8a',9,10,8,9)
        r('#273f49',-20,-10+dy,40,25); r('#8aa9a2',-17,-11+dy,34,23)
        r('#d6e5cd',-13,-12+dy,26,20); r('#375d63',-10,-8+dy,20,12)
        r('#9bf0d1',-7,-5+dy,4,5); r('#9bf0d1',3,-5+dy,4,5)
        r('#ecce80',-3,-20+dy,6,7); r('#ecce80',-6,-24+dy,12,5)
        dx,dy2=DIRECOES[direction]; px,py=cx+dx*26*scale,cy+dy2*26*scale
        points=[(px+dx*6*scale,py+dy2*6*scale),(px-dx*4*scale-dy2*5*scale,py-dy2*4*scale+dx*5*scale),(px-dx*4*scale+dy2*5*scale,py-dy2*4*scale-dx*5*scale)]
        pg.draw.polygon(s,GOLD,points)
    def tile(self,kind,x,y):
        def r(c,a,b,w,h): self.rect(c,(x+a,y+b,w,h))
        if kind=='rocha':
            r('#29473e',8,46,45,7); r('#2c4147',8,19,46,29); r('#2c4147',17,10,28,12); r('#78928c',12,20,37,24); r('#9cb1a5',18,13,26,18); r('#516d6d',31,30,18,14); r('#c0cdbc',18,14,15,5)
        elif kind=='cristal':
            r('#2a5147',13,45,35,7); r('#507f7c',12,27,15,17); r('#b3e7d6',17,19,10,23); r('#68b8af',30,16,14,30); r('#a5e8d2',34,8,7,13); r('#dbf3da',34,12,5,12); r('#e9cb84',19,22,4,5)
        else:
            r('#293f43',6,8,49,47); r('#8b9e92',8,8,45,42); r('#c2cbb1',8,8,45,7); r('#a7b7a3',11,18,39,27); r('#74877f',11,25,39,4); r('#74877f',29,15,4,10); r('#74877f',19,29,4,16)
    def board(self):
        f=FASES[self.level]; m=self.world
        self.rect(PANEL,(24,94,658,614),13); self.rect(LINE,(24,94,658,614),13,1)
        self.text(f'{self.level+1:02d} / {f.nome}',48,109,25,INK,True)
        self.text(f.objetivo,48,146,16,MUTED)
        self.screen.blit(self.terrain,(GX,GY)); self.rect(LINE,(GX-1,GY-1,612,490),0,1)
        for x,y in f.alvos:
            px,py=GX+x*T,GY+y*T
            self.rect(GOLD if (x,y) not in m.blocos else TEAL,(px+5,py+5,T-10,T-10),4,2)
            if (x,y) not in m.blocos:
                pg.draw.line(self.screen,GOLD,(px+26,py+30),(px+35,py+30),2); pg.draw.line(self.screen,GOLD,(px+30,py+26),(px+30,py+35),2)
        for x,y in f.obstaculos: self.tile('rocha',GX+x*T,GY+y*T)
        for x,y in m.recursos: self.tile('cristal',GX+x*T,GY+y*T)
        for x,y in m.blocos:
            self.tile('bloco',GX+x*T,GY+y*T)
            if (x,y) in f.alvos:
                self.rect(TEAL,(GX+x*T+4,GY+y*T+4,T-8,T-8),4,2)
        x,y=self.visual; self.robot(self.screen,GX+(x+.5)*T,GY+(y+.5)*T,m.direcao,pg.time.get_ticks()/1000 if self.auto else 0)
        self.rect('#263c43',(48,168,193,23),5)
        self.text(f'Blocos na mochila: {m.estoque}',58,171,14,GOLD,True)
        self.text(f'Alvos: {m.progresso}/{len(f.alvos)}',400,171,15,TEAL,True)
        self.rect('#29443f',(524,176,134,8),4); self.rect(TEAL,(524,176,round(134*m.progresso/len(f.alvos)),8),4) if m.progresso else None
    def editor(self):
        self.rect(PANEL,(698,94,558,614),13); self.rect(LINE,(698,94,558,614),13,1)
        self.text('Laboratório de comandos',718,111,25,INK,True)
        self.text('Monte a sequência e observe o robô executar.',718,145,15,MUTED)
        commands=[('avancar','↑  Avançar'),('esquerda','↶  Esquerda'),('direita','↷  Direita'),('coletar','◆  Coletar'),('construir','■  Construir'),('fim','Fim do laço')]
        for i,(a,label) in enumerate(commands):
            x=718+(i%3)*173; y=174+(i//3)*41
            self.button((x,y,164,34),label,lambda a=a:self.add(a),disabled=self.auto,size=15,accent=COLORS[a])
            self.rect(COLORS[a],(x+7,y+8,3,18),1)
        self.button((718,256,250,34),f'Repetir {self.repeat} vezes',lambda:self.add('repetir'),disabled=self.auto,size=15,accent=COLORS['repetir'])
        self.rect(COLORS['repetir'],(725,264,3,18),1)
        self.button((978,256,42,34),'−',lambda:self.change_repeat(-1),disabled=self.auto or self.repeat==2,size=18)
        self.button((1028,256,42,34),'+',lambda:self.change_repeat(1),disabled=self.auto or self.repeat==9,size=18)
        self.text('SEU PROGRAMA',718,308,14,MUTED,True)
        self.text(f'{len(self.program):02d} comandos',1065,308,14,MUTED)
        self.rect('#12232b',(718,332,518,242),8)
        if not self.program:
            self.text('Seu código aparecerá aqui.',977,427,16,MUTED,False,True)
            self.text('Adicione um comando para começar.',977,451,14,MUTED,False,True)
        depth=0
        for i,(a,n) in enumerate(self.program):
            if a=='fim': depth=max(0,depth-1)
            if self.scroll<=i<self.scroll+6:
                y=340+(i-self.scroll)*38; x=730+min(depth,5)*14
                for k in range(min(depth,5)):
                    self.rect('#354850',(731+k*14,y-3,1,38))
                active=i==self.active
                error=active and self.execution and self.execution.estado=='erro'
                self.rect('#493936' if error else '#395451' if active else '#243a43',(x,y,1220-x,32),5)
                self.rect(RED if error else COLORS[a],(x,y,4,32),2)
                if active: self.rect(RED if error else TEAL,(x,y,1220-x,32),5,1)
                self.text(f'{i+1:02d}',x+9,y+8,12,MUTED)
                self.text(f'Repetir {n} vezes' if a=='repetir' else LABELS[a],x+32,y+6,15,COLORS[a],True)
                if a=='repetir':
                    self.button((1005,y+3,30,26),'−',lambda i=i:self.adjust_loop(i,-1),disabled=self.auto or n<=2,size=14)
                    self.button((1040,y+3,30,26),'+',lambda i=i:self.adjust_loop(i,1),disabled=self.auto or n>=9,size=14)
                self.button((1080,y+3,29,26),'↑',lambda i=i:self.move_command(i,-1),disabled=self.auto or i==0,size=14)
                self.button((1114,y+3,29,26),'↓',lambda i=i:self.move_command(i,1),disabled=self.auto or i==len(self.program)-1,size=14)
                self.button((1182,y+3,30,26),'×',lambda i=i:self.delete(i),disabled=self.auto,size=14,accent=RED)
            if a=='repetir': depth+=1
        if len(self.program)>6:
            total=len(self.program); bar=max(10,228*6/total)
            self.rect('#2a4048',(1227,340,4,228),2)
            self.rect(TEAL,(1227,340+round((228-bar)*self.scroll/(total-6)),4,round(bar)),2)
        self.button((718,583,84,30),'↑ Lista',lambda:self.shift(-1),size=14,disabled=self.scroll==0)
        self.button((809,583,84,30),'↓ Lista',lambda:self.shift(1),size=14,disabled=self.scroll>=max(0,len(self.program)-6))
        self.button((960,583,128,30),'Desfazer',self.undo,disabled=self.auto or not self.program,size=14)
        self.button((1096,583,140,30),'Limpar código',self.clear,disabled=self.auto or not self.program,size=14)
        self.rect(LINE,(718,620,518,1))
        self.button((718,633,164,42),'Pausar' if self.auto else '▶ Executar',self.run,primary=True,disabled=not self.program)
        self.button((890,633,110,42),'Passo a passo',self.step,disabled=self.auto or not self.program,size=14)
        self.button((1008,633,108,42),'Reiniciar',self.reset,size=14)
        self.button((1124,633,112,42),f'Vel. {("1×","2×","4×")[self.speed]}',self.change_speed,size=15)
        if self.execution:
            count=len(self.execution.acoes); done=self.execution.indice
            self.text(f'Instruções executadas: {done}/{count}',718,684,12,MUTED)
            self.rect('#2b4148',(1008,690,228,4),2)
            if done: self.rect(RED if self.execution.estado=='erro' else TEAL,(1008,690,round(228*done/count),4),2)
        elif self.program:
            try:
                count=len(compilar(self.program)); label=f'Programa pronto · {count} instruções após expandir os laços'; color=TEAL
            except ErroPrograma:
                label='Revise a estrutura dos laços antes de executar.'; color=GOLD
            self.text(label,718,684,12,color)
        else:
            self.text('Espaço: executar/pausar  •  Enter: um passo  •  R: reiniciar',718,684,12,MUTED)
    def shift(self,n): self.scroll=max(0,min(max(0,len(self.program)-6),self.scroll+n))
    def change_speed(self): self.speed=(self.speed+1)%3
    def draw(self):
        self.screen.fill(BG); self.buttons=[]
        self.rect('#21353d',(24,18,55,55),10)
        self.rect(LINE,(24,18,55,55),10,1)
        self.robot(self.screen,51,46,0,0,.65)
        self.text('BlockBot',94,25,32,INK,True)
        self.text('FASES',670,18,12,MUTED,True)
        self.text(f'{len(self.solved)}/{len(FASES)} concluídas',670,42,14,TEAL if self.solved else MUTED)
        for i in range(len(FASES)):
            x=790+i*93; selected=i==self.level
            self.button((x,28,84,40),f'{"✓ " if i in self.solved else ""}{i+1:02d}',lambda i=i:self.select_level(i),primary=selected,disabled=False,size=18)
        self.rect(LINE,(24,82,1232,1))
        self.board(); self.editor()
        self.rect(PANEL,(24,722,1232,58),9); self.rect(LINE,(24,722,1232,58),9,1)
        self.rect(self.msgcolor,(24,732,4,38),2)
        status='MISSÃO CUMPRIDA' if self.execution and self.execution.estado=='vitoria' else 'REVISE O CÓDIGO' if self.msgcolor==RED else 'EM EXECUÇÃO' if self.auto else 'LABORATÓRIO'
        self.text(status,44,729,12,self.msgcolor,True)
        self.text(self.message,44,750,14,INK)
        if self.show_hint:
            self.rect('#21383e',(24,722,1232,58),9); self.rect(GOLD,(24,732,4,38),2)
            self.text('DICA DA FASE',44,729,12,GOLD,True)
            self.text(FASES[self.level].dica,44,750,14,INK)
        self.button((942,731,128,40),'Fechar dica' if self.show_hint else 'Ver dica',self.toggle_hint,size=14,accent=GOLD)
        if self.execution and self.execution.estado=='vitoria' and self.level<len(FASES)-1:
            self.button((1080,731,158,40),'Próxima fase →',lambda:self.select_level(self.level+1),primary=True,size=15)
        else:
            self.text('Escolha uma fase no topo' if self.level==len(FASES)-1 and len(self.solved)==len(FASES) else 'H: mostrar dica',1159,743,12,MUTED,False,True)
    def events(self):
        for e in pg.event.get():
            if e.type==pg.QUIT: self.running=False
            elif e.type==pg.VIDEORESIZE: self.window=pg.display.set_mode((max(640,e.w),max(400,e.h)),pg.RESIZABLE)
            elif e.type==pg.KEYDOWN:
                if e.key==pg.K_ESCAPE: self.running=False
                elif e.key==pg.K_SPACE: self.run()
                elif e.key==pg.K_RETURN: self.step()
                elif e.key==pg.K_r: self.reset()
                elif e.key==pg.K_BACKSPACE: self.undo()
                elif e.key==pg.K_h: self.toggle_hint()
            elif e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                for r,action in reversed(self.buttons):
                    if r.collidepoint(self.mouse(e.pos)): action(); break
            elif e.type==pg.MOUSEWHEEL:
                if pg.Rect(718,332,518,242).collidepoint(self.mouse(pg.mouse.get_pos())): self.shift(-e.y)
    def loop(self):
        self.draw()
        while self.running:
            dt=min(.1,self.clock.tick(60)/1000); self.events()
            if self.auto:
                self.acc+=dt; interval=(.48,.25,.12)[self.speed]
                if self.acc>=interval: self.acc=0; self.advance()
            for i in range(2): self.visual[i]+=(self.world.pos[i]-self.visual[i])*min(1,dt*18)
            self.draw(); x,y,w,h=self.view(); self.window.fill('#0c151b'); self.window.blit(pg.transform.smoothscale(self.screen,(w,h)),(x,y)); pg.display.flip()
        pg.quit()

if __name__=='__main__': Jogo().loop()
