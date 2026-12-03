# Example file showing a basic pygame "game loop"
import pygame
from mapSystem import *
# pygame setup
pygame.init()
screen = pygame.display.set_mode((1280, 800))
clock = pygame.time.Clock()
running = True

map_system = MapSystem(1280, 800, [], [])
neighbours = []


while running:
    # poll for events
    # pygame.QUIT event means the user clicked X to close your window
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    neighbours = map_system.get_adjacent(map_system.getNodeFromPos(pygame.mouse.get_pos()[0], pygame.mouse.get_pos()[1]))
    # fill the screen with a color to wipe away anything from last frame
    screen.fill("black")
    map_system.draw()
    for node in neighbours:
        pygame.draw.rect(screen, "green", node.rect)

    # RENDER YOUR GAME HERE

    # flip() the display to put your work on screen
    pygame.display.flip()

    clock.tick(60)  # limits FPS to 60

pygame.quit()



d = 5 #Time elapsed in days




timeElapsedInDays = 5




def nuclear_time_bomb(items):
    pass



def delete_items(items):
    pass


