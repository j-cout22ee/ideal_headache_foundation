import pygame
import imagens as i

class Tela_inicio:

    #Carrega os frames com o módulo imagens:
    frames_inicio = i.carregar_inicio()
    musica_fundo = 'audio/musica/entrada.ogg'
    volume = 1

    def __init__(self, ancora = (0,0)):
        
        self.ancora = ancora
        self.frame = 0
        self.tempo_atual = 0
        self.tempo_frame = 0.08
        self.imagem = self.frames_inicio[self.frame]

    
    def animar(self,dt):

        self.tempo_atual += dt

        if self.tempo_atual >= self.tempo_frame:
            self.tempo_atual -= self.tempo_frame
            self.frame += 1

            if self.frame > 23:
                self.frame = 0

            self.imagem = self.frames_inicio[self.frame]

    def desenhar(self,janela):
        janela.blit(self.imagem,self.ancora)

    def standby(self,eventos,jogo):
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_KP_ENTER or evento.key ==  pygame.K_RETURN:
                    jogo.estado = 'carregar_castelo'
                    

class Transicao:

    def __init__(self,imagem,volume):
        self.imagem = imagem
        self.alpha = 0
        self.velocidade_fade = 150
        self.volume = volume
        
        self.oculto = False
        self.tempo_oculto = 0
        self.limite_oculto = 2

        self.sombra = pygame.Surface((800, 600))
        self.sombra.fill((0,0,0))

    def resetar_estado(self, imagem, volume):
        self.imagem = imagem
        self.alpha = 0
        self.volume = volume
        self.oculto = False
        self.tempo_oculto = 0

    def atualizar(self,jogo, dt):
        if not self.oculto:
            self.alpha += self.velocidade_fade * dt
            self.alpha = min(self.alpha, 255)
            volume_atual = self.volume * (1 - self.alpha / 255)
            pygame.mixer.music.set_volume(volume_atual)
            
            if self.alpha == 255:
                self.oculto = True
                pygame.mixer.music.stop()

            self.sombra.set_alpha(self.alpha)
        else:
            self.tempo_oculto += dt
            if self.tempo_oculto >= self.limite_oculto:
                if jogo.estado == 'carregar_castelo':
                    jogo.estado = 'normal'
                elif jogo.estado == 'carregar_derrota':
                    jogo.estado = 'derrota'
                elif jogo.estado == 'carregar_vitoria':
                    jogo.estado = 'vitoria'

    def desenhar(self, janela):
        janela.blit(self.imagem, (0,0))
        janela.blit(self.sombra, (0,0))



class Tela_morte:
    def __init__(self, ancora = (0,0)):
        self.ancora = ancora
        self.tempo_descoberto = 0
        self.limite_descoberto = 1
        self.tempo_oculto = 0
        self.limite_oculto = 0.12
        self.estado_oculto = False
        self.retangulo = None

        self.imagem = pygame.image.load('imagens/estados/tela_derrota.png')

    def resetar_estado(self):
        self.tempo_descoberto = 0
        self.tempo_oculto = 0
        self.estado_oculto = False
        self.retangulo = None

    def standby(self, eventos, jogo, jogador):
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_KP_ENTER, pygame.K_RETURN):
                
                    jogo.reiniciar()
                    jogador.reiniciar()

                    jogo.transicao.resetar_estado(self.imagem, 0)
                    jogo.estado = 'carregar_castelo'
                    self.resetar_estado()


    def verificar_tempo(self,dt):

        if not self.estado_oculto:
            self.tempo_descoberto += dt
            if self.tempo_descoberto >= self.limite_descoberto:
                self.tempo_descoberto = 0
                self.estado_oculto = True

        else:
            self.retangulo = pygame.Rect(0,500,800,100)
            self.tempo_oculto += dt
            if self.tempo_oculto >= self.limite_oculto:
                self.retangulo = None
                self.tempo_oculto = 0
                self.estado_oculto = False

    def desenhar(self,janela):

        janela.blit(self.imagem,self.ancora)
        if self.retangulo is not None:
            pygame.draw.rect(janela,(0,0,0),self.retangulo)

class Tela_vitoria:

    def __init__(self):
        self.imagem = pygame.image.load(
            'imagens/estados/tela_vitoria.png'
        )

    def standby(self, eventos, jogo, jogador):

        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):

                    jogo.reiniciar()
                    jogador.reiniciar()

                    jogo.estado = 'carregar_castelo'
