# Minecraft Education > Code Builder > MakeCode > Python
# Este arquivo usa a API do Minecraft, não o Python comum.

def construir_parede():
    largura = 6
    altura = 3
    if largura < 1 or altura < 1 or largura * altura > 64:
        player.say("Use dimensoes positivas e ate 64 blocos.")
        return
    agent.teleport_to_player()
    agent.set_assist(PLACE_ON_MOVE, False)
    agent.set_item(SANDSTONE, largura * altura, 1)
    agent.set_slot(1)

    # Iniciar a dois passos do jogador, acima do primeiro bloco.
    if not agent.move(FORWARD, 2):
        player.say("Escolha uma area livre e tente novamente.")
        return
    if not agent.move(UP, 1):
        player.say("Nao ha espaco acima do Agent.")
        return

    for linha in range(altura):
        for coluna in range(largura):
            if not agent.place(DOWN):
                player.say("Nao consegui colocar um bloco.")
                return
            if coluna < largura - 1:
                if not agent.move(FORWARD, 1):
                    player.say("Caminho bloqueado.")
                    return
        # Entre as linhas, volta ao inicio e sobe um bloco.
        if linha < altura - 1:
            if largura > 1 and not agent.move(BACK, largura - 1):
                player.say("Caminho bloqueado.")
                return
            if not agent.move(UP, 1):
                player.say("Caminho bloqueado.")
                return
    player.say("Missao cumprida! Parede construida.")

player.on_chat("parede", construir_parede)
