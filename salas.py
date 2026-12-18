import pygame
from classes import classes as c
from mecanicas import mecanicas as m
import salas as s
import copy

class Sala:
    def __init__(self,x,y,largura,altura,ancora,imagem = None):
        #Atributos de espaço:
        self.x = x
        self.y = y
        self.largura = largura
        self.altura = altura
        self.imagem = imagem

        #Atributos de transição:
        self.ancora = ancora

        #Atributos de entidades:
        self.obstaculos = []
        self.inimigos = []
        self.limites = []
        self.interativos = []
        self.armadilhas = []
        self.itens = []
    
    def definir_obstaculos(self):
        
        #Filtra portas fechadas:
        self.obstaculos = []

        for objeto in self.interativos:
            if isinstance(objeto, m.Porta) and objeto.estado == 'fechada':
                self.obstaculos.append(objeto)
            elif isinstance(objeto, m.Bau):
                self.obstaculos.append(objeto)

    def verificar_limites(self,bloco,jogo):
        if bloco.x + bloco.tamanho > self.x + self.largura:
            jogo.coluna += 1
            jogo.dir_troca  = [-1,0]

        elif bloco.x < self.x:
            jogo.coluna -= 1
            jogo.dir_troca = [1,0]

        elif bloco.y + bloco.tamanho > self.y + self.altura:
            jogo.linha += 1
            jogo.dir_troca = [0,-1]
        
        elif bloco.y < self.y:
            jogo.linha -= 1
            jogo.dir_troca = [0,1]

        else:
            return

        jogo.preparar_troca()


#Configurando a sala 1:
sala1 = Sala(0,0,800,600,[0,0],pygame.image.load('imagens/salas/sala1.png'))
sala1.inimigos.extend([c.Fantasma(50,400,30,150,(0,255,0),30,50),
                       c.Fantasma(260,420,30,120,(0,255,0),30,50),])

sala1.armadilhas.extend([m.Serra_boncy(100, 300, 50, 300, (255, 0, 0), [1, -1], 15),
                         m.Serra_boncy(300, 500, 50, 400, (255, 0, 0), [-1, 1], 15)])

sala1.limites.extend([m.Retangulo(0,120,40,440,(0,255,0)),
                         m.Retangulo(40,560,720,40,(0,255,0)),
                         m.Retangulo(760,520,40,40,(0,255,0)),
                         m.Retangulo(760,320,40,40,(0,255,0)),
                         m.Retangulo(280,280,480,40,(0,255,0)),
                         m.Retangulo(280,120,40,160,(0,255,0)),
                         m.Retangulo(40,0,40,120,(0,255,0)),
                         m.Retangulo(240,0,40,120,(0,255,0)),
                         #Paredes nas portas:
                         m.Retangulo(80,-45,160,40,(0,255,0)),
                         m.Retangulo(805,360,40,160,(0,255,0))])


#Configurando sala 2:
sala2 = Sala(0,0,800,600,[0,0],pygame.image.load('imagens/salas/sala2.png'))
sala2.inimigos.extend([c.Fantasma(200,200,30,70,(0,255,0),30,50),
                       c.Fantasma(600,200,30,70,(0,255,0),30,50),
                       c.Goblin(385,160,30,100,(0,255,0),20,80)])

sala2.limites.extend([m.Retangulo(0,120,40,240,(0,255,0)),
                        m.Retangulo(760,120,40,240,(0,255,0)), 
                        m.Retangulo(0,520,40,80,(0,255,0)),
                        m.Retangulo(40,560,280,40,(0,255,0)),
                        m.Retangulo(480,560,280,40,(0,255,0)),
                        m.Retangulo(760,520,40,80,(0,255,0)),
                        m.Retangulo(40,80,280,40,(0,255,0)),
                        m.Retangulo(480,80,280,40,(0,255,0)),
                        m.Retangulo(280,0,40,80,(0,255,0)),
                        m.Retangulo(480,0,40,80,(0,255,0)),
                        #Paredes nas portas:
                        m.Retangulo(805,360,40,160,(0,255,0)),
                        m.Retangulo(-45,360,40,160,(0,255,0)),
                        m.Retangulo(320,-45,160,40,(0,255,0)),
                        m.Retangulo(320,599,160,40,(0,255,0))])

sala2.interativos.extend([m.Porta(320,0,160,120,(0,0,255),[0,1],'chave','comum')])
sala2.definir_obstaculos()

sala2.armadilhas.extend([m.Serra_boncy(350, 300, 50, 180, (255, 0, 0), [1, 0], 15)])

#Configurando sala 3:
sala3 = Sala(0,0,800,600,[0,0],pygame.image.load('imagens/salas/sala3.png'))
sala3.limites.extend([m.Retangulo(0,520,760,40,(0,255,0)),
                      m.Retangulo(760,280,40,240,(0,255,0)),
                      m.Retangulo(520,240,240,40,(0,255,0)),
                      m.Retangulo(480,280,40,80,(0,255,0)),
                      m.Retangulo(0,320,480,40,(0,255,0))])

sala3.armadilhas.extend([m.Serra_boncy(100,400,50,330,(0,0,0),[0,-1],15),
                         m.Serra_boncy(250,425,50,330,(0,0,0),[0,1],15),
                         m.Serra_boncy(400,410,50,330,(0,0,0),[0,-1],15)])

sala3.itens.extend([m.Pocao_vermelha(720,300,30,(0,0,0),50)])

sala3.inimigos.extend([c.Goblin(620,370,30,200,(0,0,0),20,80),
                       c.Goblin(620,450,30,200,(0,0,0),20,80)])

sala3.interativos.extend([m.Bau(620, 300, 30, 30, (0,0,0), [0,1], 'chaves', 'comum')])


#Configurando sala 4:
sala4 = Sala(0,0,800,600,[0,0],pygame.image.load('imagens/salas/sala4.png'))

sala4.inimigos.extend([c.Goblin(140,320,30,200,(0,0,0),20,80),
                       c.Fantasma(200,160,30,100,(0,0,0),30,50)])

sala4.interativos.extend([m.Bau(320,160,30,30,(0,0,0),[0,1],'chaves','comum')])
sala4.itens.extend([m.Pocao_vermelha(80,160,30,(0,255,0),50)])

sala4.limites.extend([m.Retangulo(40,560,40,40,(0,255,0)),
                      m.Retangulo(240,560,160,40,(0,255,0)),
                      m.Retangulo(400,120,40,440,(0,255,0)),
                      m.Retangulo(0,120,40,440,(0,255,0)),
                      m.Retangulo(40,80,360,40,(0,255,0)),
                      m.Retangulo(40,240,40,80,(0,255,0)),
                      m.Retangulo(240,240,160,80,(0,255,0))])

sala5 = Sala(0,0,800,600,[0,0],pygame.image.load('imagens/salas/sala5.png'))

sala5.limites.extend([m.Retangulo(280,560,40,40,(0,255,0)),
                      m.Retangulo(480,560,40,40,(0,255,0)),
                      m.Retangulo(240,40,40,520,(0,255,0)),
                      m.Retangulo(520,40,40,520,(0,255,0)),
                      m.Retangulo(280,0,40,120,(0,255,0)),
                      m.Retangulo(480,0,40,120,(0,255,0)),
                      #Limites nas portas
                      m.Retangulo(320,-45,160,40,(0,255,0)),
                      m.Retangulo(320,605,160,40,(0,255,0))])


sala5.inimigos.extend([c.Fantasma(385,150,30,150,(0,0,0),30,50)])
sala5.armadilhas.extend([m.Serra_boncy(385,200,50,250,(0,0,0),[1,-1],15)])

sala5.interativos.extend([m.Porta(320,0,160,120,(0,0,255),[0,1],'chave','comum')])
sala5.definir_obstaculos()

sala8 = Sala(0,0,800,600,[0,0],pygame.image.load('imagens/salas/sala8.png'))
sala8.limites.extend([m.Retangulo(0,0,800,40,(0,255,0)),
                      m.Retangulo(0,0,40,600,(0,255,0)),
                      m.Retangulo(0,560,320,40,(0,255,0)),
                      m.Retangulo(480,560,320,40,(0,255,0)),
                      m.Retangulo(760,0,40,600,(0,255,0)),
                      #Limites nas portas
                      m.Retangulo(0,599,800,40,(0,255,0))])

salas_ref = {1:sala1,
         2:sala2,
         3:sala3,
         4:sala4,
         5:sala5,
         8:sala8}

salas = copy.deepcopy(salas_ref)