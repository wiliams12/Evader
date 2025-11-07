import pygame
import json
from random import randint
from constants import *


class Player():
    def __init__(self):
        self.money = 0
        self.score = 0
        self.best_run = 0
        self.position = 0
        self.player_speed = 1
        self.obstacle_speed = 1
        # obstacle_speed is decreased
        self.money_multiplier = 1
        self.score_multiplier = 1
        self.spawn_rate = 1
        # spawn_rate is incresed as well
        self.spawn_amount = 1
        self.size = (100, 100)
        # size multiplier is an absolute size, not an avtual multiplier
        self.rect = pygame.Rect(0, 0, self.size[0], self.size[1])
        self.rect.center = (self.position + WIDTH // 2, self.rect.center[1])
        self.rect.bottom = HEIGHT * 0.85

        self.sprite = None 

            
    def set_size(self, new_size: tuple[int, int]):
        self.size = new_size
        self.rect.size = new_size
        self.rect.center = (self.position + WIDTH // 2, self.rect.center[1])
        self.rect.bottom = HEIGHT * 0.85
        if self.sprite is not None:
            self.sprite = pygame.transform.scale(self.sprite, new_size)


    def move(self, delta):
        if abs(self.position + delta) < PLAY_AREA:
            self.position += delta
            self.rect.center = (self.position+WIDTH//2, HEIGHT*0.8)
            self.rect.bottom = HEIGHT * 0.85

    def generate_money(self, FONT, colour):
        return FONT.render(str(self.money)+ " $", True, colour)
    
    def generate_score(self, FONT, colour):
        return FONT.render(str(self.score), True, colour)
    
    def generate_best_run(self, FONT, colour):
        return FONT.render("PR: "+str(self.best_run), True, colour)
    
class Leaderboard():
    def __init__(self, screen):
        self.rect = pygame.Rect(0,0, 400, 100)
        self.rect.center = (WIDTH//2, HEIGHT//4)
        self.screen = screen
        self.user_text = ""
        self.player_tag = ""
        self.best_scores = self.read_data()

    def draw(self):
        pygame.draw.rect(self.screen, WHITE, self.rect)

        text = FONT.render("Enter player tag:", True, WHITE)
        text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 4 - 100))
        self.screen.blit(text, text_rect)

        text = FONT.render(self.user_text, True, BLACK)
        text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 4))
        self.screen.blit(text, text_rect)
    
        new_width = max(400, text.get_width()+10)
        center = self.rect.center
        self.rect.width = new_width
        self.rect.center = center

        for i in range(len(self.best_scores)):
            text = FONT_SMALL.render(str(i+1)+". "+str(self.best_scores[i]["name"])+": "+str(self.best_scores[i]["score"]), True, WHITE)
            text_rect = text.get_rect(topleft=(WIDTH // 2-200, HEIGHT // 4 + 80 + 40*i))
            self.screen.blit(text, text_rect)

    def read_data(self, filename="leaderboard.json"):
        try:
            with open(filename, "r") as f:
                data = json.load(f)
                data.sort(key=lambda x: x["score"], reverse=True)
                return data[:10]


        except (FileNotFoundError, json.JSONDecodeError):
            return []
        

    def save_score(self, score, filename="leaderboard.json"):
        try:
            with open(filename, "r") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            data = []

        data.append({"name": self.player_tag, "score": score})
        with open(filename, "w") as f:
            json.dump(data, f, indent=4)

class Shop():
    def __init__(self, surface, screen, player, game):
        """
        surface is a rect where it will be drawn
        """
        self.items = self.read_data()
        self.surface = surface
        self.screen = screen
        self.player = player
        self.game = game
        self.current = 0
        self.current_map = {
            0: "money",
            1: "score",
            2: "player",
            3: "obstacle_rate",
            4: "obstacle_stats",
            5: "textures",
        }

        rect = pygame.Rect(0,0, surface.width//3.5, surface.height//2.5)
        self.item_rects = {
            0:rect.copy(),
            1:rect.copy(),
            2:rect.copy(),
            3:rect.copy(),
            4:rect.copy(),
            5:rect.copy(),
        }
        for i in range(2):
            for q in range(3):
                h = HEIGHT//2 - surface.height//4 + 80
                w = WIDTH//2
                if q == 0:
                    w -= surface.width//3
                elif q == 2:
                    w += surface.width//3
                if i == 1:
                    h += surface.height//2
                
                self.item_rects[i*3+q].center = (w, h)

    def buy(self):
        item_type = self.items[self.current_map[self.current]]
        if len(item_type) > 0:
            price = item_type[0]["price"]
            if self.player.money >= price:
                self.player.money -= price
                item = item_type[0]
                if self.current_map[self.current] == "textures":
                    # TODO: Get rid of repetition with plain texture types (side_A, side_B, obstacles...)
                    if item["texture_type"] == "ground":
                        if len(item["file_path"]) > 0:
                            self.game.ground_texture = pygame.image.load(item["file_path"]).convert()
                        else:
                            self.game.ground_texture = item["file_path"]
                    elif item["texture_type"] == "player":
                        self.player.sprite = item["file_path"]
                        self.player.sprite = pygame.image.load(item["file_path"]).convert()
                        self.player.sprite = pygame.transform.scale_by(self.player.sprite, 2.5)
                        self.player.set_size(self.player.size)
                    elif item["texture_type"] == "obstacles":
                        self.game.obstacle_texture = pygame.image.load(item["file_path"]).convert()
                    elif item["texture_type"] == "side_A":
                        self.game.side_A = pygame.image.load(item["file_path"]).convert_alpha()
                        self.game.side_A = pygame.transform.scale(self.game.side_A, (160, 350))
                    elif item["texture_type"] == "side_B":
                        self.game.side_B = pygame.image.load(item["file_path"]).convert_alpha()
                    elif item["texture_type"] == "end":
                        pass
                    else:
                        pygame.mixer.music.load(item["file_path"])
                        pygame.mixer.music.play(-1)

                elif item["multiplier_name"] != "size":
                    attr = item["multiplier_name"]
                    multiplier = item["multiplier"]
                    setattr(self.player, attr, getattr(self.player, attr) * multiplier)
                else:
                    self.player.set_size(item["multiplier"])
                
                item_type.pop(0)

                #TODO: add sound effect of success
            else:
                pass
                #TODO: add sound effect of failure


    def draw(self):
        rect = self.item_rects[self.current].copy()
        rect.width += 20
        rect.height += 20
        rect.center = self.item_rects[self.current].center
        pygame.draw.rect(self.screen, WHITE, rect, width=5)

        for i, tag in enumerate(self.items):
            pygame.draw.rect(self.screen, WHITE, self.item_rects[i])
            if len(self.items[tag]) > 0:
                text = FONT_VERY_SMALL.render(self.items[tag][0]["name"], True, BLACK)
                text_rect = text.get_rect()
                text_rect.center = self.item_rects[i].center
                self.screen.blit(text, text_rect)

                text = FONT_VERY_SMALL.render(str(self.items[tag][0]["price"]), True, BLACK)
                text_rect = text.get_rect()
                text_rect.center = (self.item_rects[i].center[0], self.item_rects[i].center[1] + 25)
                self.screen.blit(text, text_rect)

                start = (self.item_rects[i].center[0] - self.surface.width//7 + 5, self.item_rects[i].center[1] - self.surface.height//5 + 5)
                width = self.surface.width//3.5 - 5
                rect_width = width//10 - 5
                # FIXED SIZE 10 FOR EVERY CATEGORY
                for i in range(len(self.items[tag])):
                    pygame.draw.rect(self.screen, BLACK, pygame.Rect(start[0]+i*(rect_width+5), start[1], rect_width, 10))
            else:
                text = FONT_SMALL.render("Maxed out", True, BLACK)
                text_rect = text.get_rect()
                text_rect.center = self.item_rects[i].center
                self.screen.blit(text, text_rect)

            

    def read_data(self, filename="items.json"):
        try:
            with open(filename, "r") as f:
                return json.load(f)
                
        except (FileNotFoundError, json.JSONDecodeError):
            return []

class UI():
    def __init__(self, screen, player, game):
        self.player = player
        self.screen = screen
        self.rect = pygame.Rect(0,0, PLAY_AREA*2, HEIGHT*0.6)
        self.rect.center = (WIDTH//2, HEIGHT//2+80)
        self.shop = Shop(self.rect, self.screen, self.player, game)

    def draw(self):
        pygame.draw.rect(self.screen, WHITE, self.rect, width=2, border_radius=10)

        text = FONT_SMALL.render("Press SPACE to buy. To continue, press ENTER.", True, WHITE)
        text_rect = text.get_rect()
        text_rect.center = (WIDTH//2, HEIGHT*0.1)
        self.screen.blit(text, text_rect)

        self.shop.draw()
        
class MiniGame():
    def __init__(self, screen, player):
        self.screen = screen
        self.player = player
        self.obstacles = []
        self.score = 0
        self.ground_texture = None # pygame.image.load("textures\ground.png").convert()

        self.batch_size = 1
        self.batch_rate = 1
        self.batch_speed = 10

        self.side_A = None
        self.side_B = None
        self.side_A_rect = pygame.Rect(0,262,160,350)
        self.side_B_rect = pygame.Rect(PLAY_AREA*2+260,162,160,450)

        self.obstacle_texture = None

        self.SPAWN_EVENT = pygame.USEREVENT + 1
        pygame.time.set_timer(self.SPAWN_EVENT, 1000)

        self.REWARD_EVENT = pygame.USEREVENT + 2
        pygame.time.set_timer(self.REWARD_EVENT, 1000)

        self.LARGER_BATCH = pygame.USEREVENT + 3
        pygame.time.set_timer(self.LARGER_BATCH, 5000)

    def play(self):
        for obstacle in self.obstacles:
            obstacle.move((obstacle.vector[0]*self.player.obstacle_speed*self.batch_speed, obstacle.vector[1]*self.player.obstacle_speed*self.batch_speed))
        if self.check_collisions():
            return True

    def get_score(self, FONT, colour):
        return FONT.render("score: "+str(self.score), True, colour)

    def increase_batch(self):
        self.batch_size += 1

    def reward(self):
        self.player.money += self.player.money_multiplier
        self.score = round(self.score + self.player.score_multiplier)
        self.player.score = round(self.player.score + self.player.score_multiplier)

    def progressive_overload(self):
        self.batch_rate *= 0.96
        self.batch_speed *= 1.01
        self.batch_size *= 1.01

    def spawn(self):
        obstacles = round(self.player.spawn_amount*self.batch_size)
        if obstacles == 0:
            obstacles = 1
        for i in range(obstacles):
            self.obstacles.append(Obstacle((100,50)))
        self.progressive_overload()
        time = round(1000*self.player.spawn_rate*self.batch_rate)
        if time > 3000:
            time = 3000
        pygame.time.set_timer(self.SPAWN_EVENT, time)

    def check_collisions(self):
        for obstacle in self.obstacles:
            if self.player.rect.colliderect(obstacle.rect):
                return True
    
    def discard_obstacles(self):
        for obstacle in self.obstacles:
            if obstacle.y > HEIGHT*2:
                # A fixed maximum height of the obstacle - not a good practice I guess
                self.obstacles.remove(obstacle)
                

    def draw(self):
        if self.side_A is not None:
            self.screen.blit(self.side_A, self.side_A_rect)
        if self.side_B is not None:
            self.screen.blit(self.side_B, self.side_B_rect)

        if self.player.sprite is not None:
            self.screen.blit(self.player.sprite, self.player.rect)
        else:
            pygame.draw.rect(self.screen, WHITE, self.player.rect)

        for obstacle in self.obstacles:
            if self.obstacle_texture is not None:
                self.screen.blit(self.obstacle_texture, obstacle.rect)
            else:
                pygame.draw.rect(self.screen, WHITE, obstacle.rect)
        
        text = self.get_score(FONT_SMALL, WHITE)
        text_rect = text.get_rect()
        text_rect.center = (WIDTH//2, HEIGHT*0.1)
        self.screen.blit(text, text_rect)

        ground = pygame.Rect(0, 612, 1280, 108)
        if self.ground_texture is not None:
            if self.ground_texture != "":
                self.screen.blit(self.ground_texture, ground)
            elif len(self.ground_texture) == 0:
                pygame.draw.rect(self.screen, WHITE, ground)

    def reset(self):
        self.obstacles = []

        self.batch_size = 1
        self.batch_rate = 1
        self.batch_speed = 10

        if self.score > self.player.best_run:
            self.player.best_run = self.score

        self.score = 0

        # ! Bad pratice to fire of events without using them, but whatever
        self.SPAWN_EVENT = pygame.USEREVENT + 1
        pygame.time.set_timer(self.SPAWN_EVENT, 1000)

        self.REWARD_EVENT = pygame.USEREVENT + 2
        pygame.time.set_timer(self.REWARD_EVENT, 1000)

        self.LARGER_BATCH = pygame.USEREVENT + 3
        pygame.time.set_timer(self.LARGER_BATCH, 5000)

class Obstacle():
    def __init__(self, size: tuple[int, int]):
        self.rect = pygame.Rect(0,0, size[0], size[1])
        self.x = randint(WIDTH//2-PLAY_AREA, WIDTH//2+PLAY_AREA)
        self.y = -size[1]-randint(0, 3*size[1])
        self.rect.center = (self.x, self.y)
        self.vector = (0, 1)

    def move(self, delta: tuple[int, int]):
        self.x += delta[0]
        self.y += delta[1]
        self.rect.center = (self.x, self.y)