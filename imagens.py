import pygame
from classes import classes as c


def carregar_imagem(caminho):
    imagem = pygame.image.load(caminho).convert_alpha()
    return imagem


def recortar_frames(imagem, ordem_frames):
    resultado = {}


    for nome, linha in ordem_frames.items():
        frames = []


        for j in range(4):
            area = pygame.Rect(120 * j, 120 * linha, 120, 120)
            frame = imagem.subsurface(area)
            frame = pygame.transform.scale(frame, (50, 50))
            frames.append(frame)

        resultado[nome] = frames

    return resultado

def init(lista_classes):
    for elemento in lista_classes:
        imagem = carregar_imagem(elemento.caminho)
        elemento.animacoes = recortar_frames(imagem, elemento.ordem_frames)

def carregar_espadas():
    espadas = {
        'cima': carregar_imagem('imagens/projeteis/espada_cima.png'),
        'baixo': carregar_imagem('imagens/projeteis/espada_baixo.png'),
        'esquerda': carregar_imagem('imagens/projeteis/espada_esquerda.png'),
        'direita': carregar_imagem('imagens/projeteis/espada_direita.png')
    }

    return espadas

def carregar_lancas():
    lancas = {
        'cima': carregar_imagem('imagens/projeteis/lanca_cima.png'),
        'baixo': carregar_imagem('imagens/projeteis/lanca_baixo.png'),
        'esquerda': carregar_imagem('imagens/projeteis/lanca_esquerda.png'),
        'direita': carregar_imagem('imagens/projeteis/lanca_direita.png')}

    return lancas


def carregar_inicio():
    caminho = 'imagens/estados/tela_inicial/800x600/frame'
    frames = {}
    for i in range(24):
        frames[i] = pygame.image.load(f'{caminho}{i}.png')

    return frames