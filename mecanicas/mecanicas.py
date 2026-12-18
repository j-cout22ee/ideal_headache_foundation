import pygame

direcoes_animacao = {(0, -1): 'cima',
                    (0, 1): 'baixo',
                    (1, 0): 'direita',
                    (-1, 0): 'esquerda'}


#---------Fundamentos de colisão----------
class Bloco:

    def redimensionar_imagem(imagem,tamanho):
        return pygame.transform.scale(imagem,(tamanho,tamanho))

    def __init__(self,x,y,tamanho,velocidade,cor, imagem = None):
        self.x = x
        self.y = y
        self.tamanho = tamanho
        self.retangulo = pygame.Rect(x,y,tamanho,tamanho)
        self.velocidade = velocidade
        self.cor = cor
        self.imagem = imagem

    def atualizar_retangulo(self):
        self.retangulo.topleft = (round(self.x),round(self.y))

    def desenhar(self, janela):
        if self.imagem is not None:
            janela.blit(self.imagem, (self.retangulo.centerx - self.imagem.get_width()//2, self.retangulo.centery - self.imagem.get_height()//2))
        else:
            pygame.draw.rect(janela, self.cor,self.retangulo)

class Retangulo:
    def __init__(self,x,y,largura,altura,cor,imagem = None):
        self.x = x
        self.y = y
        self.largura = largura
        self.altura = altura
        self.retangulo = pygame.Rect(x,y,largura,altura)
        self.cor = cor
        self.imagem = imagem

    def desenhar(self, janela, ancora=(0,0)):

        if self.imagem is not None:
            janela.blit(self.imagem, (
                self.retangulo.centerx + ancora[0] - self.imagem.get_width()//2,
                self.retangulo.centery + ancora[1] - self.imagem.get_height()//2))


#----------Itens----------
class Item(Bloco):
    def __init__(self,x,y,tamanho,cor,nome,imagem = None):
        super().__init__(x,y,tamanho,0,cor,imagem)

        self.nome = nome

    #Verifica se o jogador colecionou o item:
    def verificar_colisao(self,jogador):
        if self.retangulo.colliderect(jogador.retangulo):
            jogador.inventario[self.nome] +=1
            return True
        else:
            return False

class Pocao_vermelha(Item):

    caminho = 'imagens/pocao_vermelha.png'

    def __init__(self,x,y,tamanho,cor,cura):
        super().__init__(x,y,tamanho,cor,'pocao_vermelha')
        
        self.cura = cura
        self.imagem = pygame.image.load(self.caminho)
        self.imagem = pygame.transform.scale(self.imagem,(110,110))

    #Cura o jogador:
    def verificar_colisao(self, jogador,itens):

        if self.retangulo.colliderect(jogador.retangulo):
            jogador.hp = min(jogador.hp + self.cura, jogador.hp_max)
            itens.remove(self)
        


#---------Projeteis----------
class Projetil(Bloco):
    def __init__(self,x,y,tamanho,velocidade,cor, direcao, dano, imagem = None):
        super().__init__(x,y,tamanho,velocidade, cor, imagem)

        self.tipo = None
        self.direcao = direcao
        self.dano = dano

        #Atributos de animação:
        self.frame_atual = 0
        self.tempo_frame = 0.12
        self.tempo_atual = 0

    def movimentar_projetil(self,dt):
            self.x += self.direcao[0] * self.velocidade * dt
            self.y += self.direcao[1] * self.velocidade * dt
            self.atualizar_retangulo()

    def colidir_projetil(self,projetil,projeteis,personagens,obstaculos):
            for personagem in personagens:
                if projetil.retangulo.colliderect(personagem.retangulo) and not personagem.intangivel:
                    personagem.receber_dano(projetil.dano)
                    personagem.verificar_kb(projetil)
                    projeteis.remove(projetil)
                    return

            for obstaculo in obstaculos:
                if projetil.retangulo.colliderect(obstaculo.retangulo):
                    projeteis.remove(projetil)
                    return

class Serra_boncy(Projetil):

    caminho = 'imagens/serra.png'
    ordem_frames = {'serra': 0}
    
    def __init__(self,x,y,tamanho,velocidade,cor, direcao, dano, imagem = None):
        super().__init__(x,y,tamanho,velocidade,cor, direcao, dano, imagem = None)

    def movimentar_projetil(self, dt, obstaculos):

        # Movimento horizontal
        self.x += self.direcao[0] * self.velocidade * dt
        self.atualizar_retangulo()

        for obstaculo in obstaculos:
            if self.retangulo.colliderect(obstaculo.retangulo):
                self.x -= self.direcao[0] * self.velocidade * dt
                self.direcao[0] *= -1
                self.atualizar_retangulo()
                break

        # Movimento vertical
        self.y += self.direcao[1] * self.velocidade * dt
        self.atualizar_retangulo()

        for obstaculo in obstaculos:
            if self.retangulo.colliderect(obstaculo.retangulo):
                self.y -= self.direcao[1] * self.velocidade * dt
                self.direcao[1] *= -1
                self.atualizar_retangulo()
                break

    def colidir_projetil(self,jogador):
        if self.retangulo.colliderect(jogador.retangulo) and not jogador.intangivel:
            jogador.receber_dano(self.dano)
            jogador.verificar_kb(self)
            jogador.ativar_invulneravel()

    def animar(self, dt):
        frames = self.animacoes['serra']
        self.tempo_atual += dt

        if self.tempo_atual >= self.tempo_frame:
            self.tempo_atual -= self.tempo_frame
            self.frame_atual += 1

        if self.frame_atual >= len(frames):
            self.frame_atual = 0

        self.imagem = frames[self.frame_atual]

class Magia(Projetil):
        
        caminho = 'imagens/spells2.png'
        ordem_frames = {'fireball cima': 0,
                        'fireball baixo': 1,
                        'fireball direita': 2,
                        'fireball esquerda': 3,
                        'zap cima': 4,
                        'zap baixo': 5,
                        'zap direita': 6,
                        'zap esquerda': 7,}
        def __init__(self,x,y,tamanho,velocidade,cor, orientacao, direcao, dano, tipo, imagem = None):
            super().__init__(x,y,tamanho,velocidade,cor, direcao, dano, imagem)

            self.tipo = tipo
            self.orientacao = orientacao #Para animar

        def determinar_animacao(self):
            lado = direcoes_animacao[tuple(self.orientacao)]
            animacao = f'{self.tipo} {lado}'
            return animacao

        def animar(self,dt):
            frames = self.animacoes[self.determinar_animacao()]
            self.tempo_atual += dt

            if self.tempo_atual >= self.tempo_frame:
                self.tempo_atual -= self.tempo_frame
                self.frame_atual += 1

            if self.frame_atual >= len(frames):
                 self.frame_atual = 0

            self.imagem = frames[self.frame_atual]


#----------Ataques----------
class Ataque:
    def __init__(self, dono, dano, retangulo, imagem = None):
        self.dono = dono
        self.dano = dano
        self.retangulo = retangulo
        self.imagem = imagem

    def desenhar(self, janela):
        if self.imagem is not None:
            janela.blit(self.imagem, self.retangulo.topleft)

    #Pensado apenas para o jogador
    def verificar_colisao(self,jogador,inimigos):
        cura_mana = 10

        for inimigo in inimigos:
            if self.retangulo.colliderect(inimigo.retangulo) and not inimigo.intangivel:
                inimigo.receber_dano(self.dano)
                inimigo.verificar_kb(self)
                inimigo.calcular_dir_kb(self)
                jogador.recuperar_mana(cura_mana)
                

#----------Objetos de Progressão----------
class Obj_interacao(Retangulo):
    def __init__(self, x, y, largura, altura, cor, orientacao, imagem=None ):
        super().__init__(x, y, largura, altura, cor, imagem)

        self.orientacao = orientacao

    def calcular_distancia(self,jogador):
        
        #Calcula a distancia entre centros:
        x = self.retangulo.centerx - jogador.retangulo.centerx
        y = self.retangulo.centery - jogador.retangulo.centery
        norma = ( x**2 + y **2) ** 0.5

        #Calcula as diagonais dos objetos de interação:
        diagonal_self = (self.largura ** 2 + self.altura ** 2) ** 0.5
        diagonal_jogador = (2 * jogador.tamanho ** 2) ** 0.5

        #Verifica distância de interação:
        if norma <= diagonal_jogador/2 + diagonal_self/2:
            return True
        else:
            return False

    def verificar_orientacao(self,jogador):

        #Verifica direção que jogador está virado:
        orientacao_jogador = [-1 * i for i in jogador.orientacao]

        if orientacao_jogador == self.orientacao:
            return True
        else:
            return False

    def verificar_botao_int(self,eventos):

        #Verifica botão de interação:
        for evento in eventos:
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_a:
                    return True
        else:
            return False


class Bau(Obj_interacao):

    imagem_chave = pygame.image.load('imagens/chave.png')
    imagem_chave = pygame.transform.scale(imagem_chave,(15,30))
    
    def determinar_imagem(self,estado,tipo):
        caminho = f'imagens/bau_{tipo}_{estado}.png'
        imagem = pygame.image.load(caminho)
        return imagem
        
    def __init__(self, x, y, largura, altura, cor, orientacao, item, tipo):
        super().__init__(x, y, largura, altura, cor, orientacao)

        self.mostrar_chave = False
        self.inicio_chave = 0
        self.tempo_chave = 1200

        self.estado = 'fechado'
        self.item = item
        self.tipo = tipo
        self.imagem = self.determinar_imagem(self.estado,self.tipo)
        self.imagem = pygame.transform.scale(self.imagem,(80,80))

    def desenhar(self, janela, ancora=(0,0)):

        # Desenha o baú
        janela.blit(self.imagem, (
            self.retangulo.centerx + ancora[0] - self.imagem.get_width() // 2,
            self.retangulo.centery + ancora[1] - self.imagem.get_height() // 2
        ))

        # Desenha a chave temporariamente
        if self.mostrar_chave:
            if pygame.time.get_ticks() - self.inicio_chave < self.tempo_chave:

                janela.blit(self.imagem_chave, (
                    self.retangulo.centerx + ancora[0] - self.imagem_chave.get_width() // 2,
                    self.retangulo.top + ancora[1] - self.imagem_chave.get_height()
                ))

            else:
                self.mostrar_chave = False

    def verificar_interacao(self,jogador,eventos):

        if self.estado == 'fechado':
            if self.calcular_distancia(jogador):
                if self.verificar_orientacao(jogador):
                    if self.verificar_botao_int(eventos):
                        jogador.inventario.append('chave')
                        self.estado = 'aberto'
                        self.imagem = self.determinar_imagem(self.estado,self.tipo)
                        self.imagem = pygame.transform.scale(self.imagem,(80,80))

                        self.inicio_chave = pygame.time.get_ticks()
                        self.mostrar_chave = True

class Porta(Obj_interacao):

    def determinar_imagem(self,tipo):
        caminho = f'imagens/porta_{tipo}.png'
        imagem = pygame.image.load(caminho)
        return imagem

    def __init__(self, x, y, largura, altura, cor, orientacao, chave, tipo):
        super().__init__(x, y, largura, altura, cor, orientacao)

        self.estado = 'fechada'

        self.chave = chave
        self.tipo = tipo
        self.imagem = self.determinar_imagem(self.tipo)

    def verificar_interacao(self,jogador,eventos):

        if self.calcular_distancia(jogador):
            if self.verificar_orientacao(jogador):
                if self.verificar_botao_int(eventos):
                    if self.chave in jogador.inventario:
                        self.estado = 'aberta'
                        jogador.inventario.remove(self.chave)