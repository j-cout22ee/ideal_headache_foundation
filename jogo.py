import salas as s

class Jogo:

    mapa = [[7,8,9],
            [4,5,6],
            [1,2,3]]
    
    def __init__(self,jogador):
        
        self.jogador = jogador
        self.estado = 'inicio'
        self.transicao = None

        #Atributos de localização:
        self.linha = 2
        self.coluna = 1

        #Atributos de troca:
        self.dir_troca = [0,0]
        self.sala_antiga = None
        self.sala_atual = s.salas[self.mapa[self.linha][self.coluna]]

    def preparar_troca(self):
        self.sala_antiga = self.sala_atual
        self.sala_atual = s.salas[self.mapa[self.linha][self.coluna]]

        if self.dir_troca == [1,0]:
            self.sala_atual.ancora[0] = self.sala_antiga.x - self.sala_atual.largura

        elif self.dir_troca == [-1,0]:
            self.sala_atual.ancora[0] = self.sala_antiga.x + self.sala_antiga.largura

        elif self.dir_troca == [0,1]:
            self.sala_atual.ancora[1] = self.sala_antiga.y - self.sala_atual.altura

        elif self.dir_troca == [0,-1]:
            self.sala_atual.ancora[1] = self.sala_antiga.y + self.sala_antiga.altura

        self.estado = 'troca'

    def trocar_sala(self, dt):
        velocidade = 500

        # Identifica o eixo da transição
        eixo = 0 if self.dir_troca[0] != 0 else 1

        # Calcula o deslocamento das salas
        destino = [self.sala_atual.x, self.sala_atual.y][eixo]
        distancia = destino - self.sala_atual.ancora[eixo]
        movimento = self.dir_troca[eixo] * velocidade * dt

        # Impede que as salas ultrapassem o destino
        if abs(distancia) <= abs(movimento):
            movimento = distancia

        # Calcula o movimento permitido do jogador
        if eixo == 0:
            limite = (
                self.sala_atual.x + self.sala_atual.largura - self.jogador.tamanho
                if movimento > 0
                else self.sala_atual.x)

            if movimento > 0:
                movimento_jogador = min(movimento, limite - self.jogador.x)
            else:
                movimento_jogador = max(movimento, limite - self.jogador.x)

            self.jogador.x += movimento_jogador

        else:
            limite = (
                self.sala_atual.y + self.sala_atual.altura - self.jogador.tamanho
                if movimento > 0
                else self.sala_atual.y
            )

            if movimento > 0:
                movimento_jogador = min(movimento, limite - self.jogador.y)
            else:
                movimento_jogador = max(movimento, limite - self.jogador.y)

            self.jogador.y += movimento_jogador

        # Desloca as duas salas igualmente
        for sala in [self.sala_antiga, self.sala_atual]:
            sala.ancora[eixo] += movimento

        self.jogador.atualizar_retangulo()

        #Reseta os atributos de sala para próxima transição:
        if self.sala_atual.ancora[eixo] == destino:
            self.sala_antiga = None
            self.dir_troca = [0, 0]
            self.estado = 'normal'

    
    def reiniciar(self):

        #Retorna as coordenadas da sala inicial:
        self.linha = 2
        self.coluna = 1

        #Reseta as salas a padrão inicial:
        s.salas = s.copy.deepcopy(s.salas_ref)

        #Recupera a sala inicial com base nas coordenadas:
        self.sala_atual = s.salas[self.mapa[self.linha][self.coluna]]
        self.sala_antiga = None