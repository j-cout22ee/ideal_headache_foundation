import pygame
import random
from mecanicas import  mecanicas as m

class Personagem(m.Bloco):

    animacoes = {}
    direcoes_animacao = {
    (0, -1): 'cima',
    (0, 1): 'baixo',
    (1, 0): 'direita',
    (-1, 0): 'esquerda'}

    def __init__(self,x,y,tamanho,velocidade,cor,dano,hp,imagem = None):
        super().__init__(x,y,tamanho,velocidade,cor,imagem)

        # Atributos de animacao:
        self.animacao_atual = None
        self.frame_atual = 0
        self.tempo_animacao = 0
        self.tempo_frame = 0.12

        # Atributos de direcao:
        self.direcao = [0,0]
        self.orientacao = [0,1]
        self.p_anterior = [0,0]

        # Atributos de combate:
        self.hp = hp
        self.hp_max = hp
        self.dano = dano
        self.ataques = []
        self.projeteis = []

        self.estado = 'normal'

        # Atributos de knockback
        self.status_kb = 'off'
        self.direcao_kb = [0,0]
        self.velocidade_kb = 400
        self.freio_kb = -1200

        # Atributos de dash
        self.status_dash = 'off'
        self.direcao_dash = [0,0]
        self.velocidade_dash = 600
        self.freio_dash = -1200

        # Atributos de invulnerabilidade
        self.invulneravel = False
        self.tempo_invulneravel = 0
        self.limite_invulneravel = 0.8
        self.intangivel = False

    # Funções de animação:
    def determinar_animacao(self):
        if self.estado == 'normal':
            acao = 'andar'
            if self.direcao == [0,0]:
                self.frame_atual = 0
                self.tempo_animacao = 0
        else:
            acao = self.estado
        orientacao = self.direcoes_animacao[tuple(self.orientacao)]
        self.animacao_atual = f'{acao} {orientacao}'

    def animar(self, dt):
        frames = self.animacoes[self.animacao_atual]

        self.tempo_animacao += dt

        if self.tempo_animacao >= self.tempo_frame:
            self.tempo_animacao -= self.tempo_frame
            self.frame_atual += 1

        if self.frame_atual >= len(frames):

            if self.estado == 'ataque':
                self.ataques.clear()
                self.estado = 'normal'
            elif self.estado == 'magia':
                self.estado = 'normal'
            elif self.estado == 'atirar':
                self.estado = 'normal'

            self.frame_atual = 0
            self.tempo_animacao = 0

            self.determinar_animacao()
            frames = self.animacoes[self.animacao_atual]

        self.imagem = frames[self.frame_atual]

    def desenhar(self, janela):

        if self.imagem is not None:

            imagem = self.imagem

            if self.invulneravel:
                imagem = self.imagem.copy()
                imagem.set_alpha(150)

            janela.blit(imagem, (
                self.retangulo.centerx - imagem.get_width()//2,
                self.retangulo.centery - imagem.get_height()//2
            ))

        else:
            super().desenhar(janela)

    def desenhar_status(self, janela, fonte, x = 30, y = 20, mana = True, largura = 200, altura = 10):

        espacamento = 6

        # Barra de vida
        pygame.draw.rect(janela, (80, 80, 80),
                        (x, y, largura, altura))

        largura_hp = int(largura * max(0, self.hp) / self.hp_max)

        pygame.draw.rect(janela, (0, 220, 0),
                        (x, y, largura_hp, altura))

        texto_hp = fonte.render('HP', True, (255, 255, 255))
        janela.blit(texto_hp, (x - 20, y - 4))

        if mana:
            # Barra de mana
            y += altura + espacamento

            pygame.draw.rect(janela, (80, 80, 80),
                            (x, y, largura, altura))

            largura_mana = int(largura * max(0, self.mana) / self.mana_max)

            pygame.draw.rect(janela, (0, 120, 255),
                            (x, y, largura_mana, altura))

            texto_mana = fonte.render('MP', True, (255, 255, 255))
            janela.blit(texto_mana, (x - 20, y - 4))

    def atualizar_invulneravel(self,dt):
        if self.invulneravel == True:
            self.tempo_invulneravel += dt

        if self.tempo_invulneravel >= self.limite_invulneravel:
            self.invulneravel = False
            self.intangivel = False
            self.tempo_invulneravel = 0

    def ativar_invulneravel(self):
        self.invulneravel = True
        self.intangivel = True

    def movimentar_dash(self,dt,obstaculos,inimigos):
        self.x += self.direcao_dash[0] * self.velocidade_dash * dt
        self.y += self.direcao_dash[1] * self.velocidade_dash * dt
        self.atualizar_retangulo()

        # Colisão com obstáculos
        for obj in obstaculos:
            if self.retangulo.colliderect(obj.retangulo):
                self.x = self.p_anterior[0]
                self.y = self.p_anterior[1]
                self.atualizar_retangulo()
                self.estado = 'normal'
                self.velocidade_dash = 0
                break

        # Colisão com inimigos
        if self.estado == 'dash':
            for obj in inimigos:
                if self.retangulo.colliderect(obj.retangulo):

                    if self.intangivel or obj.intangivel:
                        continue

                    self.x = self.p_anterior[0]
                    self.y = self.p_anterior[1]
                    self.atualizar_retangulo()
                    self.receber_dano(obj.dano)
                    self.verificar_kb(obj)
                    self.velocidade_dash = 0
                    break

        self.velocidade_dash = max(
            0, self.velocidade_dash + self.freio_dash * dt
        )

        if self.velocidade_dash == 0 and self.estado == 'dash':
            self.estado = 'normal'


    def calcular_dir_kb(self, bloco):
        dx = self.retangulo.centerx - bloco.retangulo.centerx
        dy = self.retangulo.centery - bloco.retangulo.centery


        modulo = (dx**2 + dy**2)**0.5


        if modulo > 0:
            return [dx / modulo, dy / modulo]


        return [1, 0]


    def verificar_kb(self,bloco):
        self.ataques.clear()
        self.estado = 'knockback'
        self.direcao_kb = self.calcular_dir_kb(bloco)


    def movimentar_kb(self,dt,obstaculos):
        self.x += self.direcao_kb[0] * self.velocidade_kb * dt
        self.y += self.direcao_kb[1] * self.velocidade_kb * dt
        self.atualizar_retangulo()
        for obj in obstaculos:
            if self.retangulo.colliderect(obj.retangulo):
                self.velocidade_kb = 0
                self.x = self.p_anterior[0]
                self.y = self.p_anterior[1]
                self.atualizar_retangulo()
                break

        self.velocidade_kb = max(0, self.velocidade_kb + self.freio_kb * dt)


        if self.velocidade_kb == 0:
            self.estado = 'normal'
            self.velocidade_kb = 400


    def executar_estado(self,dt,obstaculos,inimigos):


        if self.estado == 'knockback':
            self.movimentar_kb(dt,obstaculos)
        elif self.estado == 'dash':
            self.movimentar_dash(dt,obstaculos,inimigos)
        elif self.estado == 'normal':
            self.calcular_direcao()
            self.movimentar(dt,obstaculos,inimigos)
       
    def calcular_direcao():
        pass


    def guardar_anterior(self):
        self.p_anterior = [self.x,self.y]


    def movimentar(self, dt, obstaculos):
        if self.estado == 'normal':
            self.x += self.direcao[0] * self.velocidade * dt
            self.atualizar_retangulo()


            for obj in obstaculos:
                if self.retangulo.colliderect(obj.retangulo):
                    self.verificar_kb()
                    self.x = self.p_anterior[0]
                    self.atualizar_retangulo()


            self.y += self.direcao[1] * self.velocidade * dt
            self.atualizar_retangulo()


            for obj in obstaculos:
                if self.retangulo.colliderect(obj.retangulo):
                    self.verificar_kb()
                    self.y = self.p_anterior[1]
                    self.atualizar_retangulo()


    # Funções de combate
    def receber_dano(self, dano):
        if not self.invulneravel:
            self.hp -= dano
            self.ativar_invulneravel()


class Jogador(Personagem):


    caminho = 'imagens/knight2.png'
    ordem_frames = {'andar cima': 0,
                    'andar baixo': 1,
                    'andar direita': 2,
                    'andar esquerda': 3,
                    'ataque cima': 4,
                    'ataque baixo': 5,
                    'ataque direita': 6,
                    'ataque esquerda': 7,
                    'dash cima': 8,
                    'dash baixo': 9,
                    'dash direita': 10,
                    'dash esquerda': 11,
                    'magia cima': 12,
                    'magia baixo': 13,
                    'magia direita': 14,
                    'magia esquerda': 15,
                    'flecha cima': 16,
                    'flecha baixo': 17,
                    'flecha direita': 18,
                    'flecha esquerda': 19,
                    'knockback cima': 20,
                    'knockback baixo' : 21,
                    'knockback direita' : 22,
                    'knockback esquerda' : 23,}
   
    def __init__(self,x,y,tamanho,velocidade,cor,dano,hp):
        super().__init__(x,y,tamanho,velocidade,cor,dano,hp)

        self.orientacao = [0,-1]
        self.limite_invulneravel = 2
        self.tempo_frame = 0.06

        self.mana = 100
        self.mana_max = 100
        self.custo_mana = 20


        self.inventario = []
        self.hp_max = 150

    def reiniciar(self):

        self.inventario = []
        self.hp = self.hp_max
        self.mana = self.mana_max
        
        # Estado e direção
        self.estado = 'normal'
        self.direcao = [0, 0]
        self.orientacao = [0, -1]

        # Knockback
        self.status_kb = 'off'
        self.direcao_kb = [0, 0]
        self.velocidade_kb = 400

        # Dash
        self.status_dash = 'off'
        self.direcao_dash = [0, 0]
        self.velocidade_dash = 600

        # Invulnerabilidade
        self.invulneravel = False
        self.intangivel = False
        self.tempo_invulneravel = 0

        # Ataques e projéteis
        self.ataques.clear()
        self.projeteis.clear()

        # Animação
        self.frame_atual = 0
        self.tempo_animacao = 0
        self.animacao_atual = None

        # Posição inicial
        self.x = 380
        self.y = 560
        self.atualizar_retangulo()
        self.p_anterior = [self.x, self.y]

    def recuperar_mana(self, quantidade):
        self.mana = min(self.mana + quantidade, self.mana_max)

    def calcular_orientacao(self):
        #Trata as direções cardinais
        if 1 in self.direcao or -1 in self.direcao:
            self.orientacao = self.direcao.copy()
       
        #Trata as diagonais
        elif abs(self.direcao[0]) == abs(self.direcao[1]) and self.direcao != [0,0]:
            for i in range(len(self.direcao)):
                if self.orientacao[i] * self.direcao[i] < 0:
                    self.orientacao[i] *= -1

    def calcular_direcao(self):
        # Calcula o vetor direção
        self.direcao = [0,0]
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_DOWN]:
            self.direcao[1] += 1
        if teclas[pygame.K_UP]:
            self.direcao[1] -= 1
        if teclas[pygame.K_LEFT]:
            self.direcao[0] -= 1
        if teclas[pygame.K_RIGHT]:
            self.direcao[0] += 1
       
        # Normaliza o vetor direção
        modulo = (self.direcao[0] ** 2 + self.direcao[1] ** 2) ** 0.5
        if modulo > 0:
            self.direcao[0] /= modulo
            self.direcao[1] /= modulo

        self.calcular_orientacao()

    def movimentar(self, dt, obstaculos, inimigos):

        self.guardar_anterior()

        self.x += self.direcao[0] * self.velocidade * dt
        self.atualizar_retangulo()

        for obj in obstaculos:
            if self.retangulo.colliderect(obj.retangulo):
                self.x = self.p_anterior[0]
                self.atualizar_retangulo()
                break

        self.y += self.direcao[1] * self.velocidade * dt
        self.atualizar_retangulo()

        for obj in obstaculos:
            if self.retangulo.colliderect(obj.retangulo):
                self.y = self.p_anterior[1]
                self.atualizar_retangulo()
                break

        for inimigo in inimigos:
            if self.retangulo.colliderect(inimigo.retangulo):
                if not self.intangivel and not inimigo.intangivel:
                    self.receber_dano(inimigo.dano)
                    self.verificar_kb(inimigo)
                    break

    def atacar(self,espadas):
        if self.estado != 'normal' or self.ataques:
            return


        largura = 50
        altura = 10

        if self.orientacao == [1, 0]:
            imagem = pygame.transform.scale(espadas['direita'],(largura,altura))
            hitbox = pygame.Rect(self.retangulo.centerx - 5,
                                 self.retangulo.centery,
                                 largura,altura)
                       
        elif self.orientacao == [-1, 0]:
            imagem = pygame.transform.scale(espadas['esquerda'],(largura,altura))
            hitbox = pygame.Rect(
                self.retangulo.centerx - largura + 5,
                self.retangulo.centery,
                largura, altura)

        elif self.orientacao == [0, -1]:
            imagem = pygame.transform.scale(espadas['cima'],(altura,largura))
            hitbox = pygame.Rect(
                self.retangulo.centerx + 6,
                self.retangulo.centery - largura + 5,
                altura, largura)

        else:
            imagem = pygame.transform.scale(espadas['baixo'],(altura,largura))
            hitbox = pygame.Rect(
                self.retangulo.centerx + 6,
                self.retangulo.centery - 5,
                altura, largura)

        self.ataques.append(m.Ataque(self, self.dano, hitbox,imagem))
        self.estado = 'ataque'
        self.hitbox = hitbox
        self.frame_atual = 0
        self.tempo_animacao = 0

    def atirar(self):
        if self.estado != 'normal' or self.projeteis:
            return
        if self.mana < self.custo_mana:
            return
        if self.direcao == [0,0]:
            dir_projetil = self.orientacao.copy()
        else:
            dir_projetil = self.direcao.copy()
        self.projeteis.append(m.Magia(self.retangulo.centerx - 10, self.retangulo.centery - 10, 20, 400,(0,0,255),self.orientacao,dir_projetil,40,'fireball'))
        self.mana -= self.custo_mana
        self.estado = 'magia'
        self.frame_atual = 0
        self.tempo_atual = 0

    def verificar_inputs(self, evento,espadas):
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_d:
                self.atacar(espadas)
            if evento.key == pygame.K_e:
                self.atirar()




class Fantasma(Personagem):


    caminho = 'imagens/ghost2.png'
    ordem_frames = {'andar cima' : 0,
                    'andar baixo' : 1,
                    'andar direita' : 2,
                    'andar esquerda' : 3,
                    'knockback cima' : 4,
                    'knockback baixo' : 5,
                    'knockback direita' : 6,
                    'knockback esquerda' : 7}


    def __init__(self, x, y, tamanho, velocidade, cor, dano, hp):
        super().__init__(x, y, tamanho, velocidade, cor, dano, hp)

        self.hp_max = 50


    def ativar_invulneravel(self):
        self.invulneravel = True
        self.intangivel = True
        self.tempo_invulneravel = 0


    def calcular_orientacao(self):
        x,y = self.direcao
        if x == 0 and y == 0:
            return
        if abs(x) > abs(y):
            self.orientacao = [1 if x > 0 else -1, 0]
        else:
            self.orientacao = [0, 1 if y > 0 else -1]


    def calcular_direcao(self,bloco):
        self.direcao[0] = bloco.x - self.x
        self.direcao[1] = bloco.y - self.y
        modulo = (self.direcao[0] ** 2 + self.direcao[1] ** 2) ** 0.5
        if modulo > 0:
            self.direcao[0] /= modulo
            self.direcao[1] /= modulo


        self.calcular_orientacao()


    def movimentar(self, dt,jogador,obstaculos,inimigos):
        if self.estado == 'normal':
            self.x += self.direcao[0] * self.velocidade * dt
            self.y += self.direcao[1] * self.velocidade * dt
            self.atualizar_retangulo()

        for inimigo in inimigos:
            if inimigo is not self and self.retangulo.colliderect(inimigo.retangulo):
                self.verificar_kb(inimigo)

        for obstaculo in obstaculos:
            if self.retangulo.colliderect(obstaculo.retangulo):
                self.ativar_invulneravel()


    def movimentar_dash():
        pass


    def executar_estado(self,dt,obstaculos,jogador,inimigos):


        if self.estado == 'knockback':
            self.movimentar_kb(dt,obstaculos)
        elif self.estado == 'dash':
            self.movimentar_dash()
        elif self.estado == 'normal':
            self.calcular_direcao(jogador)
            self.movimentar(dt,jogador,obstaculos,inimigos)


class Goblin(Personagem):


    caminho = 'imagens/goblin2.png'
    ordem_frames = {'andar cima' : 0,
                    'andar baixo' : 1,
                    'andar direita' : 2,
                    'andar esquerda' : 3,
                    'atirar cima': 4,
                    'atirar baixo': 5,
                    'atirar direita': 6,
                    'atirar esquerda': 7,
                    'knockback cima': 8,
                    'knockback baixo': 9,
                    'knockback direita': 10,
                    'knockback esquerda': 11}


    def __init__(self,x,y,tamanho,velocidade,cor,dano,hp):
        super().__init__(x,y,tamanho, velocidade, cor, dano, hp)

        self.hp_max = 80


        #Atributos de movimentação:
        self.velocidade_afastamento = 400
       
        #Atributos de ataque:
        self.tempo_carga= 0.5
        self.carga_atual = 0
        self.tempo_cooldown = 1.5
        self.cooldown_atual = 1
        self.raio_ataque = 175


    def ativar_invulneravel(self):
        super().ativar_invulneravel()
        self.cooldown_atual = self.tempo_cooldown
        


    #Calcula raio de ação
    def calcular_dist(self,jogador):
        x = jogador.retangulo.x - self.retangulo.x
        y = jogador.retangulo.y - self.retangulo.y


        distancia = (x ** 2 + y ** 2) ** 0.5
       
        return distancia

    def calcular_orientacao(self):
        x,y = self.direcao
        if x == 0 and y == 0:
            return
        if abs(x) > abs(y):
            self.orientacao = [1 if x > 0 else -1, 0]
        else:
            self.orientacao = [0, 1 if y > 0 else -1]

    def calcular_direcao(self,jogador):
        self.direcao[0] = jogador.retangulo.centerx - self.retangulo.centerx
        self.direcao[1] = jogador.retangulo.centery - self.retangulo.centery
       
        modulo = (self.direcao[0] ** 2 + self.direcao[1] ** 2) ** 0.5
        if modulo > 0:
            self.direcao[0] /= modulo
            self.direcao[1] /= modulo
        self.calcular_orientacao()

    def atacar(self):
        if self.carga_atual >= self.tempo_carga:

            lado = self.direcoes_animacao[tuple(self.orientacao)]
            imagem = self.lancas[lado]

            largura = 50
            altura = 10

            if self.orientacao[0] == 0:
                imagem = pygame.transform.scale(imagem, (altura, largura))
            else:
                imagem = pygame.transform.scale(imagem,(largura,altura))


            projetil = m.Projetil(
                self.retangulo.centerx,
                self.retangulo.centery,
                20,
                500,
                (255, 0, 0),
                self.direcao.copy(),
                self.dano,
                imagem
            )

            self.projeteis.append(projetil)
            self.carga_atual = 0
            self.cooldown_atual = 0


    def movimentar(self, jogador, dt, obstaculos):

        self.calcular_direcao(jogador)
        distancia = self.calcular_dist(jogador)

        if self.cooldown_atual <= self.tempo_cooldown:
            self.cooldown_atual += dt
            return

        velocidade_movimento = 0

        if distancia < 150:
            velocidade_movimento = -self.velocidade_afastamento

        elif 170 <= distancia < 300:
            velocidade_movimento = self.velocidade

        # Verifica distância de ataque
        if distancia <= self.raio_ataque:
            self.carga_atual += dt

            if self.carga_atual >= self.tempo_carga:
                self.estado = 'atirar'

        # Movimento no eixo X
        x_anterior = self.x

        self.x += self.direcao[0] * velocidade_movimento * dt
        self.atualizar_retangulo()

        for obj in obstaculos:
            if self.retangulo.colliderect(obj.retangulo):
                self.x = x_anterior
                self.atualizar_retangulo()
                break

        # Movimento no eixo Y
        y_anterior = self.y

        self.y += self.direcao[1] * velocidade_movimento * dt
        self.atualizar_retangulo()

        for obj in obstaculos:
            if self.retangulo.colliderect(obj.retangulo):
                self.y = y_anterior
                self.atualizar_retangulo()
                break

    def executar_estado(self,dt,obstaculos,jogador):

        if self.estado == 'knockback':
            self.movimentar_kb(dt,obstaculos)
        elif self.estado == 'dash':
            self.movimentar_dash()
        elif self.estado == 'normal':
            self.movimentar(jogador,dt,obstaculos)
        elif self.estado == 'atirar':
            self.atacar()

class Chefe(Personagem):
    
    caminho = 'imagens/dragon.png'
    
    ordem_frames = {
        'andar cima': 0,
        'andar baixo': 1,
        'andar direita': 2,
        'andar esquerda': 3}

    def __init__(self, x, y, tamanho, velocidade, cor, dano, hp):
        super().__init__(x, y, tamanho, velocidade, cor, dano, hp)

        # Fases
        self.fase = 1

        # Estados do chefe
        self.estado = 'standby'
        self.tempo_estado = 0
        self.tempo_limite = 1.0

        # Ataques
        self.cooldown_ataque = 1
        self.tempo_entre_ataques = 2

        #Atributos de bola de fogo:
        self.velocidade_fogo = 250
        
        #Atributos de investida:
        self.direcao_investida = [0, 0]
        self.velocidade_investida = 450
        

        # Ciclo de ataques
        self.indice_ataque = 0

        # Morte
        self.tempo_morte = 0
        self.morte_finalizada = False

    def calcular_direcao(self, jogador):

        x = jogador.retangulo.centerx - self.retangulo.centerx
        y = jogador.retangulo.centery - self.retangulo.centery

        norma = (x**2 + y**2)**0.5

        if norma > 0:
            self.direcao = [x / norma, y / norma]

        if abs(x) > abs(y):
            self.orientacao = [1 if x > 0 else -1, 0]
        else:
            self.orientacao = [0, 1 if y > 0 else -1]

        return norma

    def selecionar_ataque(self):
        ataque = random.choice(['investida','bola_fogo','perseguir'])
        self.estado = ataque

    def investida(self,jogador,obstaculos,dt):
        if self.direcao_investida == [0,0]:
            self.calcular_direcao(jogador)
            self.direcao_investida = self.direcao.copy()

        self.x += self.direcao_investida[0] * self.velocidade_investida * dt
        self.y += self.direcao_investida[1] * self.velocidade_investida * dt
        self.atualizar_retangulo()

        for obstaculo in obstaculos:
            if self.retangulo.colliderect(obstaculo.retangulo):
                self.x = self.p_anterior[0]
                self.y = self.p_anterior[1]
                self.atualizar_retangulo()
                self.estado = 'standby'
                self.direcao_investida = [0,0]
                return

        if self.retangulo.colliderect(jogador.retangulo):
            jogador.receber_dano(self.dano)
            jogador.verificar_kb(self)
   
    def disparar_serra(self):

        serra = m.Serra_boncy(
            self.retangulo.centerx,
            self.retangulo.centery,
            25,
            self.velocidade_serra,
            (255, 0, 255),
            self.direcao.copy(),
            self.dano)

        return serra

    def atualizar_fase(self, jogo):

        porcentagem = self.hp / self.hp_max

        if porcentagem <= 0.25 and self.fase < 4:
            jogo.sala_atual.armadilhas.append(self.disparar_serra())
            self.fase = 4

        elif porcentagem <= 0.50 and self.fase < 3:
            jogo.sala_atual.armadilhas.append(self.disparar_serra())
            self.fase = 3

        elif porcentagem <= 0.75 and self.fase < 2:
            jogo.sala_atual.armadilhas.append(self.disparar_serra())
            self.fase = 2
    
    def perseguir(self, jogador, obstaculos, dt):

        self.tempo_estado += dt

        self.calcular_direcao(jogador)

        self.x += self.direcao[0] * self.velocidade * dt
        self.y += self.direcao[1] * self.velocidade * dt
        self.atualizar_retangulo()

        for obstaculo in obstaculos:
            if self.retangulo.colliderect(obstaculo.retangulo):
                self.x = self.p_anterior[0]
                self.y = self.p_anterior[1]
                self.atualizar_retangulo()
                self.estado = 'standby'
                self.tempo_estado = 0
                return

        if self.tempo_estado >= self.tempo_perseguicao:
            self.estado = 'standby'
            self.tempo_estado = 0

    def fogo(self, jogador, obstaculos, dt):

        distancia = self.calcular_direcao(jogador)

        self.tempo_estado += dt

        if distancia <= 100 and self.tempo_estado < 1.5:

            direcao = [-self.direcao[0], -self.direcao[1]]

            self.x += direcao[0] * self.velocidade_afastamento * dt
            self.y += direcao[1] * self.velocidade_afastamento * dt
            self.atualizar_retangulo()

            for obstaculo in obstaculos:
                if self.retangulo.colliderect(obstaculo.retangulo):
                    self.x = self.p_anterior[0]
                    self.y = self.p_anterior[1]
                    self.atualizar_retangulo()
                    break

        else:
            projetil = m.Magia(
                self.retangulo.centerx,
                self.retangulo.centery,
                25,
                self.velocidade_fogo,
                (255, 0, 0),
                self.orientacao.copy(),
                self.direcao.copy(),
                self.dano,
                'fireball'
            )

            self.projeteis.append(projetil)

            self.estado = 'perseguir'
            self.tempo_estado = 0

    def iniciar_investida(self):

        self.direcao_investida = self.direcao.copy()
        self.tempo_investida = 0.65
        self.estado_chefe = 'investida'

    def morrer(self):

        if self.estado_chefe != 'morte':
            self.estado_chefe = 'morte'
            self.tempo_morte = 0
            self.projeteis.clear()

    def atualizar(self, dt, jogador, obstaculos):

        if self.hp <= 0:
            self.morrer()

        if self.estado_chefe == 'morte':
            self.tempo_morte += dt

            if self.tempo_morte >= 1.5:
                self.morte_finalizada = True

            return

        self.atualizar_fase()

        self.cooldown_ataque -= dt

        distancia = self.calcular_direcao(jogador)

        self.guardar_anterior()

        if self.estado_chefe == 'aproximar':

            if distancia > 280:
                self.movimentar_chefe(
                    dt, obstaculos, self.velocidade, self.direcao
                )

            elif self.cooldown_ataque <= 0:
                self.escolher_ataque(jogador)

        elif self.estado_chefe == 'investida':

            velocidade = self.velocidade_investida

            if self.fase >= 2:
                velocidade *= 1.25

            if self.fase >= 3:
                velocidade *= 1.25

            movimento = self.movimentar_chefe(
                dt, obstaculos, velocidade,
                self.direcao_investida
            )

            self.tempo_investida -= dt

            if not movimento or self.tempo_investida <= 0:
                self.estado_chefe = 'recuperacao'
                self.tempo_estado = 0

            if self.retangulo.colliderect(jogador.retangulo):
                jogador.receber_dano(self.dano)
                jogador.verificar_kb(self)

        elif self.estado_chefe == 'rajada':

            self.tempo_orbe -= dt

            if self.tempo_orbe <= 0 and self.orbes_restantes > 0:

                self.disparar_orbe(jogador)
                self.orbes_restantes -= 1
                self.tempo_orbe = self.intervalo_orbes

            if self.orbes_restantes == 0:
                self.estado_chefe = 'recuperacao'
                self.tempo_estado = 0

        elif self.estado_chefe == 'recuperacao':

            self.tempo_estado += dt

            if self.tempo_estado >= 0.9:
                self.estado_chefe = 'aproximar'
                self.cooldown_ataque = self.tempo_entre_ataques

    def executar_estado(self, dt, jogador, obstaculos, jogo):

        if self.hp <= 0:
            self.estado = 'morte'

        if self.estado == 'morte':
            self.morrer(dt, jogo.sala_atual)

        elif self.estado == 'perseguir':
            self.perseguir(jogador, dt, obstaculos)

        elif self.estado == 'investida':
            self.investida(jogador, obstaculos, dt)

        elif self.estado == 'fogo':
            self.fogo(jogador, obstaculos, dt)