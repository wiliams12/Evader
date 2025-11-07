import pygame
from classes import *
from constants import *

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tycoon Game")
icon = pygame.image.load("textures\player.png")
pygame.display.set_icon(icon)

clock = pygame.time.Clock() 

running = True
running_ = True

player = Player()
game = MiniGame(screen, player)
leaderboard = Leaderboard(screen)
ui = UI(screen, player, game)

while running_:
    # TODO: encapsulate logic in Leaderboard
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            running_ = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                leaderboard.user_text = leaderboard.user_text[:-1]
            elif event.key == pygame.K_RETURN:
                if leaderboard.user_text.strip() != "":
                    leaderboard.player_tag = leaderboard.user_text
                    running_ = False
            else:
                if len(leaderboard.user_text) < 20:
                    leaderboard.user_text += event.unicode

    screen.fill(BLACK)
    leaderboard.draw()
    pygame.display.flip()
    clock.tick(60)

in_game = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            leaderboard.save_score(player.score)
            running = False
        elif in_game and event.type == game.SPAWN_EVENT:
            game.spawn()
        elif in_game and event.type == game.REWARD_EVENT:
            game.reward()
        elif in_game and event.type == game.LARGER_BATCH:
            game.increase_batch()
        if event.type == pygame.KEYDOWN and not in_game:
            if event.key == pygame.K_LEFT:
                if ui.shop.current - 1 >= 0:
                    ui.shop.current -= 1
            elif event.key == pygame.K_RIGHT:
                if ui.shop.current + 1 < 6:
                    ui.shop.current += 1
            elif event.key == pygame.K_DOWN:
                if ui.shop.current + 3 < 6:
                    ui.shop.current += 3
            elif event.key == pygame.K_UP:
                if ui.shop.current - 3 >= 0:
                    ui.shop.current -= 3
            elif event.key == pygame.K_RETURN:
                in_game = True
            elif event.key == pygame.K_SPACE:
                ui.shop.buy()

    keys = pygame.key.get_pressed()
    if in_game:
        speed = player.player_speed
        if keys[pygame.K_LSHIFT]:
            speed *= 0.25
        if keys[pygame.K_LEFT]:
            player.move(-speed)
        elif keys[pygame.K_RIGHT]:
            player.move(speed)

        if game.play():
            game.reset()
            in_game = False

    screen.fill(BLACK)
    text = player.generate_money(FONT, WHITE)
    text_rect = text.get_rect()
    text_rect.topright = (WIDTH*0.95, HEIGHT*0.1)
    screen.blit(text, text_rect)

    text = player.generate_best_run(FONT_SMALL, WHITE)
    text_rect = text.get_rect()
    text_rect.topleft = (WIDTH*0.05, HEIGHT*0.2)
    screen.blit(text, text_rect)

    text = player.generate_score(FONT, WHITE)
    text_rect = text.get_rect()
    text_rect.topleft = (WIDTH*0.05, HEIGHT*0.1)
    screen.blit(text, text_rect)

    if in_game:
        game.draw()
    else:
        ui.draw()
    
    pygame.display.flip()
    clock.tick(60)

pygame.quit()