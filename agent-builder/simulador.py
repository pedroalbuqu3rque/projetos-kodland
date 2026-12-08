"""Modelo offline da lógica do Agent. Não conecta ao Minecraft."""

def construir(largura=6, altura=3):
    if (type(largura) is not int or type(altura) is not int
            or largura < 1 or altura < 1 or largura * altura > 64):
        raise ValueError('Escolha dimensões positivas com até 64 blocos.')
    x, y = 0, 1
    blocos = set()
    for linha in range(altura):
        for coluna in range(largura):
            blocos.add((x, y - 1))
            if coluna < largura - 1:
                x += 1
        if linha < altura - 1:
            x -= largura - 1
            y += 1
    return blocos

if __name__ == '__main__':
    largura, altura = 6, 3
    blocos = construir(largura, altura)
    for y in reversed(range(altura)):
        print(' '.join('[]' if (x, y) in blocos else '..' for x in range(largura)))
    print(f'Parede concluída: {len(blocos)} blocos.')
