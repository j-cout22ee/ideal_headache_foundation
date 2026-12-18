import pygame
from classes import classes as c
from mecanicas import mecanicas as m
import imagens as i
import jogo as j
import estados as e
import asyncio


async def main():
    pygame.init()
    pygame.font.init()

    # Cria janela do jogo
    janela = pygame.display.set_mode((800, 600))
    pygame.display.set_caption('Game 8-bit1')
    fonte_status = pygame.font.Font(None, 16)

    telinha = e.Tela_inicio()
    tela_morte = e.Tela_morte()
    tela_vitoria = e.Tela_vitoria()

    pygame.mixer.music.load(telinha.musica_fundo)
    pygame.mixer.music.set_volume(telinha.volume)
    pygame.mixer.music.play(-1)

    classes_animadas = [c.Jogador, c.Fantasma, m.Magia, c.Goblin,m.Serra_boncy]
    i.init(classes_animadas)
    c.Goblin.lancas = i.carregar_lancas()


    # Instancia objetos
    bloco1 = c.Jogador(380, 560, 30, 200, (255, 0, 0), 20, 150)
    bloco1.espadas = i.carregar_espadas()
    jogo = j.Jogo(bloco1)

    # Armazena listas para percorrer
    obstaculos = jogo.sala_atual.obstaculos
    inimigos = jogo.sala_atual.inimigos
    personagens = [bloco1] + inimigos

    # Variáveis de controle de loop
    rodando = True
    clock = pygame.time.Clock()

    # Loop principal de jogo
    while rodando:

        dt = clock.tick(60) / 1000

        # Verifica eventos
        eventos = pygame.event.get()
        
        for evento in eventos:

            if evento.type == pygame.QUIT:
                rodando = False

            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    rodando = False

            if jogo.estado == 'normal':
                bloco1.verificar_inputs(evento,bloco1.espadas)

                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_s and bloco1.estado == 'normal':
                        bloco1.velocidade_dash = 600
                        bloco1.status_dash = 'on'
                        bloco1.estado = 'dash'

                        if bloco1.direcao != [0, 0]:
                            bloco1.direcao_dash = bloco1.direcao.copy()
                        else:
                            bloco1.direcao_dash = bloco1.orientacao.copy()



        # Atualizações durante o jogo normal
        if jogo.estado == 'normal':

            for objeto in jogo.sala_atual.interativos:
                objeto.verificar_interacao(bloco1, eventos)

            jogo.sala_atual.definir_obstaculos()
            obstaculos = jogo.sala_atual.limites + jogo.sala_atual.obstaculos

            inimigos = jogo.sala_atual.inimigos

            # Guarda posição anterior
            bloco1.guardar_anterior()

            # Executa estado do jogador
            bloco1.executar_estado(dt, obstaculos, inimigos)

            # Verifica ataques
            for ataque in bloco1.ataques:
                ataque.verificar_colisao(bloco1,inimigos)

            # Atualiza projéteis do jogador
            for projetil in bloco1.projeteis.copy():
                projetil.movimentar_projetil(dt)
                projetil.colidir_projetil(
                    projetil,
                    bloco1.projeteis,
                    inimigos,
                    obstaculos
                )

            # Atualiza inimigos
            for inimigo in inimigos:
                
                inimigo.guardar_anterior()

                if isinstance(inimigo, c.Goblin):
                    inimigo.executar_estado(dt, obstaculos, bloco1)

                elif isinstance(inimigo, c.Fantasma):
                    inimigo.executar_estado(dt, obstaculos, bloco1, inimigos)

                # Atualiza projéteis dos inimigos
                for projetil in inimigo.projeteis.copy():
                    projetil.movimentar_projetil(dt)

                    projetil.colidir_projetil(
                        projetil,
                        inimigo.projeteis,
                        [bloco1],
                        obstaculos
                    )

            # Verifica vida do jogador
            if bloco1.hp <= 0:
                imagem = janela.copy()
                volume = pygame.mixer.music.get_volume()

                jogo.transicao = e.Transicao(imagem,volume)
                jogo.estado = 'carregar_derrota'
                
                await asyncio.sleep(0)
                continue



            # Verifica limites da sala
            jogo.sala_atual.verificar_limites(bloco1, jogo)

            # Remove projéteis fora da janela
            for projetil in bloco1.projeteis.copy():

                if projetil.x < 0 or projetil.x > 800 - projetil.tamanho:
                    bloco1.projeteis.remove(projetil)

                elif projetil.y < 0 or projetil.y > 600 - projetil.tamanho:
                    bloco1.projeteis.remove(projetil)

            for armadilha in jogo.sala_atual.armadilhas:
                armadilha.movimentar_projetil(dt, obstaculos)
                armadilha.colidir_projetil(bloco1)
                armadilha.animar(dt)

            for item in jogo.sala_atual.itens.copy():
                item.verificar_colisao(bloco1,jogo.sala_atual.itens)

            # Atualiza invulnerabilidade
            for inimigo in inimigos:
                inimigo.atualizar_invulneravel(dt)

            bloco1.atualizar_invulneravel(dt)

            # Remove inimigos derrotados da lista local
            jogo.sala_atual.inimigos = [inimigo for inimigo in jogo.sala_atual.inimigos if inimigo.hp > 0]
            personagens = [bloco1] + inimigos

            # Atualiza animações
            for personagem in personagens:

                personagem.determinar_animacao()
                personagem.animar(dt)

                for projetil in bloco1.projeteis:
                    projetil.determinar_animacao()
                    projetil.animar(dt)

        # Atualizações durante a troca de sala
        elif jogo.estado == 'troca':

            jogo.trocar_sala(dt)

            #Verifica se jogador chegou ao ouro:
            if jogo.estado == 'normal' and jogo.linha == 0 and jogo.coluna == 1:

                imagem = janela.copy()
                volume = pygame.mixer.music.get_volume()

                jogo.transicao = e.Transicao(imagem, volume)
                jogo.estado = 'carregar_vitoria'



        #--------------------Desenho com base no estado--------------------
        janela.fill((0,0,0))

        if jogo.estado == 'inicio':

            telinha.standby(eventos, jogo)
            telinha.animar(dt)
            telinha.desenhar(janela)

        elif jogo.estado == 'carregar_castelo':

            if jogo.transicao is None:
                jogo.transicao = e.Transicao(telinha.imagem,telinha.volume)

            jogo.transicao.atualizar(jogo, dt)
            jogo.transicao.desenhar(janela)

            if jogo.estado == 'normal':
                pygame.mixer.music.load('audio/musica/castelo.ogg')
                pygame.mixer.music.set_volume(1)
                pygame.mixer.music.play(-1)

        elif jogo.estado == 'carregar_derrota':
            
            jogo.transicao.atualizar(jogo,dt)
            jogo.transicao.desenhar(janela)

        elif jogo.estado == 'derrota':

            tela_morte.standby(eventos,jogo,bloco1)
            tela_morte.verificar_tempo(dt)
            tela_morte.desenhar(janela)

        elif jogo.estado == 'carregar_vitoria':

            jogo.transicao.atualizar(jogo, dt)
            jogo.transicao.desenhar(janela)

        elif jogo.estado == 'vitoria':

            tela_vitoria.standby(eventos, jogo, bloco1)
            janela.blit(tela_vitoria.imagem, (0, 0))


        elif jogo.estado == 'troca':

            salas = [jogo.sala_antiga, jogo.sala_atual]

            # Desenha as imagens das duas salas
            for sala in salas:
                janela.blit(sala.imagem, sala.ancora)

            # Desenha os elementos das salas
            for sala in salas:

                # Obstáculos
                for objeto in sala.interativos:

                    if isinstance(objeto, m.Porta) and objeto.estado == 'aberta':
                        continue
                    objeto.desenhar(janela, sala.ancora)

                # Inimigos
                for inimigo in sala.inimigos:

                    if inimigo.imagem is None:
                        inimigo.determinar_animacao()
                        inimigo.animar(0)

                    posicao = (
                        inimigo.x + sala.ancora[0],
                        inimigo.y + sala.ancora[1]
                    )

                    janela.blit(inimigo.imagem, posicao)

                # Armadilhas
                for armadilha in sala.armadilhas:

                    if armadilha.imagem is None:
                        armadilha.determinar_animacao()
                        armadilha.animar(0)

                    posicao = (
                        armadilha.x + sala.ancora[0],
                        armadilha.y + sala.ancora[1]
                    )

                    janela.blit(armadilha.imagem, posicao)

        else:

            obstaculos = (jogo.sala_atual.limites + jogo.sala_atual.obstaculos)
            inimigos = jogo.sala_atual.inimigos
            personagens = [bloco1] + inimigos

            janela.blit(jogo.sala_atual.imagem, jogo.sala_atual.ancora)

            # Desenha obstáculos
            for obstaculo in jogo.sala_atual.interativos:
                if isinstance(obstaculo, m.Porta) and obstaculo.estado == 'aberta':
                    continue
                obstaculo.desenhar(janela)

            for ataque in bloco1.ataques:
                ataque.desenhar(janela)

            # Desenha personagens
            for personagem in personagens:
                personagem.desenhar(janela)
        
                if personagem != bloco1:
                    largura = personagem.tamanho
                    x = personagem.x + personagem.tamanho / 2 - largura / 2
                    y = personagem.y - 15

                    personagem.desenhar_status(
                        janela, fonte_status,
                        x, y,
                        mana=False,
                        largura=largura,
                        altura = 5
                        )

                # Desenha projeteis
                for projetil in personagem.projeteis:
                    projetil.desenhar(janela)

            for armadilha in jogo.sala_atual.armadilhas:
                armadilha.desenhar(janela)

            for item in jogo.sala_atual.itens:
                item.desenhar(janela)



        if jogo.estado in ('troca', 'normal','game_over'):
            bloco1.desenhar(janela)
            bloco1.desenhar_status(janela, fonte_status)

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())
