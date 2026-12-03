import math

import pygame

from node import Node


class MapSystem:
    def __init__(self, sizeX, sizeY, obstacles, spawn):
        #Grid map is 40 * 25
        self.size = 32
        self.sizeX = sizeX
        self.sizeY = sizeY
        self.nodeX = sizeX / self.size
        self.nodeY = sizeY / self.size

        #Node data
        self.non_traversable_nodes = []
        self.nodes = []
        self.obstacles = obstacles
        self.spawns = spawn
        self.discovered_nodes = []
        self.initNode()
        self.setObstacles()
        self.setSpawn()

    def initNode(self):
        y = 0
        while y < self.nodeY:
            self.nodes.append([])
            x = 0
            while x < self.nodeX:
                self.nodes[y].append(Node(x * self.size, y * self.size, self.size))
                x += 1
            y += 1

    def draw(self):
        for i in self.nodes:
            for node in i:
                if not node.discovered and not node.isSpawn:
                    pygame.draw.rect(pygame.display.get_surface(), "black", node.rect)

    def setSpawn(self):
        for item in self.nodes:
            for node in item:
                if node.rect.collidelist(self.spawns) >= 0:
                    node.isSpawn = 1

    def setObstacles(self):
        for item in self.nodes:
            for node in item:
                if node.rect.collidelist(self.obstacles) >= 0:
                    node.traversable = 0
                    self.non_traversable_nodes.append(node)

    def is_out_of_bound(self, x, y):
        if x < 0 or x >= len(self.nodes[0]):
            return True
        if y < 0 or y >= len(self.nodes):
            return True
        return False

    def get_adjacent(self, node):
        adj_node = []
        x, y = round(node.grid_id[0]), round(node.grid_id[1])
        #Left
        if not self.is_out_of_bound(x - 1, y):
            adj_node.append(self.nodes[y][x - 1])
        #Top
        if not self.is_out_of_bound(x, y- 1):
            adj_node.append(self.nodes[y - 1][x])
        #Right
        if not self.is_out_of_bound(x + 1, y):
            adj_node.append(self.nodes[y][x + 1])
        #Bottoms
        if not self.is_out_of_bound(x, y+ 1):
            adj_node.append(self.nodes[y + 1][x])
        return adj_node

    def handle_fog(self, origin_node, vision):
        for _node in self.discovered_nodes:
            _node.discovered = 0
        self.discovered_nodes = []
        self._handle_fog(origin_node, vision, origin_node)

    def _handle_fog(self, node, vision, originNode):
        distToPlayer = math.hypot(node.rect.centerx - originNode.rect.centerx, node.rect.centery - originNode.rect.centery)
        if not node.discovered and distToPlayer <= vision:
            node.discovered = 1
            for _obstacle in self.obstacles:
                if _obstacle.clipline(node.rect.centerx, node.rect.centery, originNode.rect.centerx, originNode.rect.centery):
                    if node.traversable:
                        node.discovered = 0
                        break
            if node.discovered:
                self.discovered_nodes.append(node)
                for _node in self.get_adjacent(node):
                    if not _node.discovered:
                        self._handle_fog(_node, vision, originNode)


    def getEntityNode(self, _entity):
        x = _entity.rect.x / self.sizeX
        y = _entity.rect.y / self.sizeY
        x *= self.nodeX
        y *= self.nodeY
        return self.nodes[round(y)][round(x)]

    def getNodeFromPos(self, pos_x, pos_y):
        x = pos_x / self.sizeX
        y = pos_y / self.sizeY
        x *= self.nodeX
        y *= self.nodeY
        return self.nodes[round(y)][round(x)]