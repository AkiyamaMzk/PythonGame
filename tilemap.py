import pygame
import pytmx
from pytmx.util_pygame import load_pygame

class TileMap:
    def __init__(self, filename):
        self.tmx_data = load_pygame(filename)
        self.width = self.tmx_data.width * self.tmx_data.tilewidth
        self.height = self.tmx_data.height * self.tmx_data.tileheight

    def draw(self, surface, camera_x=0, camera_y=0):
        for layer in self.tmx_data.visible_layers:
            if isinstance(layer, pytmx.TiledTileLayer):
                for x, y, gid in layer:
                    tile = self.tmx_data.get_tile_image_by_gid(gid)
                    if tile:
                        surface.blit(tile, (x * self.tmx_data.tilewidth - camera_x,
                                            y * self.tmx_data.tileheight - camera_y))

            elif isinstance(layer, pytmx.TiledObjectGroup):
                for obj in layer:
                    if hasattr(obj, 'gid'):
                        tile = self.tmx_data.get_tile_image_by_gid(obj.gid)
                        if tile:
                            surface.blit(tile, (obj.x - camera_x, obj.y - camera_y - tile.get_height()))
