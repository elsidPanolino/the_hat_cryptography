from graph import graph_hat, graph_with_list_coordinates
from kite import Kite, z_limit
import matplotlib.pyplot as plt
from test_sorting import data_list as sort_basis

from test import hexagon, triangle, parallelogram, pentagon

class Hat:
    def __init__(self, head, is_flipped = False):
        self.head = head
        self.is_flipped = is_flipped
        
    def getKites(self):
        kites = [self.head]
        if not self.is_flipped:
            kites.append([self.head[0],self.head[1],z_limit(self.head[2]+1)])
            
    def generate_hat(kite, position):
        hat_list = []
        if position == 0:
            hat_list.append(kite)
            hat_list.append((kite[0], kite[1], z_limit(kite[2]+1)))
            hat_list.append((kite[0], kite[1], z_limit(kite[2]+2)))
            hat_list.append((kite[0], kite[1], z_limit(kite[2]+3)))

        
            
# TRANSFORMATION
def translate(array, position=0):
    result = []
    for sublist in array:
        new_sublist = []
        for j in sublist:
            coords = list(j)
            
            if position == 1:
                coords[0] += 1
                
            if position == 2:
                coords[1] += 1
                
            if position == 3:
                coords[1] += 1
                coords[0] -= 1
                
            if position == 4:
                coords[0] -= 1
                
            if position == 5:
                coords[1] -= 1
                
            if position == 6:
                coords[1] -= 1
                coords[0] += 1
                
            new_sublist.append(tuple(coords))
        result.append(new_sublist)
    return result


def rotate(array, angle):
    for i in array:
        pass

def reflect(array, direction = "horizontal"):
    result = []
    new_z = [3, 2, 1, 0, 5, 4]
    for sublist in array:
        new_sublist = []
        for j in sublist:
            coords = list(j)
            
            if direction == 0:
                coords[0] = coords[0]*-1
                coords[1] = coords[1]+(-1*coords[0])
                coords[2] = new_z[coords[2]]
                
            if direction == 1:
                pass
                
            new_sublist.append(tuple(coords))
        result.append(new_sublist)
    return result

def rotate(array, angle_index):
    
    if angle_index > 5:
        angle_index = angle_index % 6
        
    result = []
    angles = [60, 120, 180, 240, 300, 360]
    for sublist in array:
        new_sublist = []
        for j in sublist:
            coords = list(j)
            
            x, y = coords[0], coords[1]
            
            angle = angles[angle_index]
            
            if angle == 60:
                coords[0], coords[1] = -y, x + y
            elif angle == 120:
                coords[0], coords[1] = -x - y, x
            elif angle == 180:
                coords[0], coords[1] = -x, -y
            elif angle == 240:
                coords[0], coords[1] = y, -x - y
            elif angle == 300:
                coords[0], coords[1] = x+y, -x
            else:
                return array
            
            coords[2] = z_limit(coords[2]+angle_index+1)
                
            new_sublist.append(tuple(coords))
        result.append(new_sublist)
    return result


def sort(data, sort_basis):
    basis = sort_basis.copy()
    sorted_list = []
    for i in basis:
        for j in data:
            if i in j:
                sorted_list.append(j)
                for k in j:
                    basis.remove(k)
    return(sorted_list)

# Define your updated data list
data_list = [
    [(0, 0, 4), (0, 0, 5), (0, 0, 0), (0, 0, 1), (1, 0, 3), (1, 0, 4), (1, -1, 2), (1, -1, 1)],
    [(-1, 0, 5), (-1, 0, 0), (-1, 0, 1), (-1, 0, 2), (-1, 1, 4), (-1, 1, 5), (0, 0, 3), (0, 0, 2)],
    [(0, 1, 4), (0, 1, 5), (0, 1, 0), (0, 1, 1), (1, 1, 3), (1, 1, 4), (1, 0, 2), (1, 0, 1)],
    [(-1, 2, 3), (-1, 2, 4), (-1, 2, 5), (-1, 2, 0), (0, 1, 2), (0, 1, 3), (-1, 1, 1), (-1, 1, 0)],
    [(1, -1, 0), (1, -1, 5), (1, -1, 4), (1, -1, 3), (0, -1, 1), (0, -1, 0), (1, -2, 2), (1, -2, 3)],
    [(0, -1, 2), (0, -1, 3), (0, -1, 4), (0, -1, 5), (0, -2, 1), (0, -2, 2), (-1, -1, 0), (-1, -1, 5)],
    [(2, -1, 0), (2, -1, 1), (2, -1, 2), (2, -1, 3), (1, 0, 5), (1, 0, 0), (2, 0, 4), (2, 0, 3)],
    [(-2, 1, 5), (-2, 1, 0), (-2, 1, 1), (-2, 1, 2), (-2, 2, 4), (-2, 2, 5), (-1, 1, 3), (-1, 1, 2)],
    [(-2, 0, 4), (-2, 0, 5), (-2, 0, 0), (-2, 0, 1), (-1, 0, 3), (-1, 0, 4), (-1, -1, 2), (-1, -1, 1)],
    [(1, -2, 4), (1, -2, 5), (1, -2, 0), (1, -2, 1), (2, -2, 3), (2, -2, 4), (2, -3, 2), (2, -3, 1)],
    [(2, -2, 5), (2, -2, 0), (2, -2, 1), (2, -2, 2), (2, -1, 4), (2, -1, 5), (3, -2, 3), (3, -2, 2)],
    [(1, 1, 5), (1, 1, 0), (1, 1, 1), (1, 1, 2), (1, 2, 4), (1, 2, 5), (2, 1, 3), (2, 1, 2)],
    [(0, 2, 5), (0, 2, 0), (0, 2, 1), (0, 2, 2), (0, 3, 4), (0, 3, 5), (1, 2, 3), (1, 2, 2)],
    [(-1, 3, 1), (-1, 3, 0), (-1, 3, 5), (-1, 3, 4), (-1, 2, 2), (-1, 2, 1), (0, 2, 3), (0, 2, 4)],
    [(-2, -1, 4), (-2, -1, 5), (-2, -1, 0), (-2, -1, 1), (-1, -1, 3), (-1, -1, 4), (-1, -2, 2), (-1, -2, 1)],
    [(-2, 3, 5), (-2, 3, 0), (-2, 3, 1), (-2, 3, 2), (-2, 4, 4), (-2, 4, 5), (-1, 3, 3), (-1, 3, 2)],
    [(2, 0, 5), (2, 0, 0), (2, 0, 1), (2, 0, 2), (2, 1, 4), (2, 1, 5), (3, 0, 3), (3, 0, 2)],
    [(0, -2, 3), (0, -2, 4), (0, -2, 5), (0, -2, 0), (1, -3, 2), (1, -3, 3), (0, -3, 1), (0, -3, 0)],
    [(-2, 2, 0), (-2, 2, 1), (-2, 2, 2), (-2, 2, 3), (-3, 3, 5), (-3, 3, 0), (-2, 3, 4), (-2, 3, 3)],
    [(1, -3, 4), (1, -3, 5), (1, -3, 0), (1, -3, 1), (2, -3, 3), (2, -3, 4), (2, -4, 2), (2, -4, 1)],
    [(-3, 2, 1), (-3, 2, 0), (-3, 2, 5), (-3, 2, 4), (-3, 1, 2), (-3, 1, 1), (-2, 1, 3), (-2, 1, 4)],
    [(-3, 1, 3), (-3, 1, 4), (-3, 1, 5), (-3, 1, 0), (-2, 0, 2), (-2, 0, 3), (-3, 0, 1), (-3, 0, 0)],
    [(-3, -1, 5), (-3, -1, 0), (-3, -1, 1), (-3, -1, 2), (-3, 0, 4), (-3, 0, 5), (-2, -1, 3), (-2, -1, 2)],
    [(3, -4, 0), (3, -4, 1), (3, -4, 2), (3, -4, 3), (2, -3, 5), (2, -3, 0), (3, -3, 4), (3, -3, 3)],
    [(3, -3, 5), (3, -3, 0), (3, -3, 1), (3, -3, 2), (3, -2, 4), (3, -2, 5), (4, -3, 3), (4, -3, 2)],
    [(3, -1, 3), (3, -1, 4), (3, -1, 5), (3, -1, 0), (4, -2, 2), (4, -2, 3), (3, -2, 1), (3, -2, 0)],
    [(3, 0, 1), (3, 0, 0), (3, 0, 5), (3, 0, 4), (3, -1, 2), (3, -1, 1), (4, -1, 3), (4, -1, 4)],
    [(-1, -2, 3), (-1, -2, 4), (-1, -2, 5), (-1, -2, 0), (0, -3, 2), (0, -3, 3), (-1, -3, 1), (-1, -3, 0)],
    [(0, 3, 0), (0, 3, 1), (0, 3, 2), (0, 3, 3), (-1, 4, 5), (-1, 4, 0), (0, 4, 4), (0, 4, 3)],
    [(-1, 4, 1), (-1, 4, 2), (-1, 4, 3), (-1, 4, 4), (-2, 4, 0), (-2, 4, 1), (-2, 5, 5), (-2, 5, 4)],
    [(1, 3, 3), (1, 3, 4), (1, 3, 5), (1, 3, 0), (2, 2, 2), (2, 2, 3), (1, 2, 1), (1, 2, 0)],
    [(3, 1, 1), (3, 1, 2), (3, 1, 3), (3, 1, 4), (2, 1, 0), (2, 1, 1), (2, 2, 5), (2, 2, 4)],
    [(4, 0, 0), (4, 0, 1), (4, 0, 2), (4, 0, 3), (3, 1, 5), (3, 1, 0), (4, 1, 4), (4, 1, 3)],
    [(4, -1, 5), (4, -1, 0), (4, -1, 1), (4, -1, 2), (4, 0, 4), (4, 0, 5), (5, -1, 3), (5, -1, 2)],
    [(3, 2, 1), (3, 2, 2), (3, 2, 3), (3, 2, 4), (2, 2, 0), (2, 2, 1), (2, 3, 5), (2, 3, 4)],
    [(4, 2, 2), (4, 2, 3), (4, 2, 4), (4, 2, 5), (4, 1, 1), (4, 1, 2), (3, 2, 0), (3, 2, 5)],
    [(5, 0, 0), (5, 0, 1), (5, 0, 2), (5, 0, 3), (4, 1, 5), (4, 1, 0), (5, 1, 4), (5, 1, 3)],
    [(6, -1, 1), (6, -1, 2), (6, -1, 3), (6, -1, 4), (5, -1, 0), (5, -1, 1), (5, 0, 5), (5, 0, 4)],
    [(5, -2, 5), (5, -2, 0), (5, -2, 1), (5, -2, 2), (5, -1, 4), (5, -1, 5), (6, -2, 3), (6, -2, 2)],
    [(4, -2, 4), (4, -2, 5), (4, -2, 0), (4, -2, 1), (5, -2, 3), (5, -2, 4), (5, -3, 2), (5, -3, 1)],
]


# translated = translate(data_list, 1)
# reflected = reflect(data_list, 0)
# rotated = rotate(data_list, 4)
graph_with_list_coordinates(data_list, "Original")
# graph_with_list_coordinates(rotated, "Rotated")
# graph_hat(translated, "Translated")
# graph_hat(reflected, "Reflected")

# print("Original", data_list)
# print("\n\n\nRotated", rotated)

# print("Original", data_list)
# print("SORTED\n", sort(data_list, sort_basis))


rotated_triangle = rotate(triangle, 4)
hexagon1 = translate(hexagon, 2)
hexagon1 = translate(hexagon1, 2)

hexagon2 = translate(hexagon, 3)
hexagon2 = translate(hexagon2, 3)
hexagon2 = translate(hexagon2, 5)

hexagon3 = rotate(hexagon, 3)
hexagon3 = translate(hexagon3, 6)
hexagon3 = translate(hexagon3, 1)


all = rotated_triangle + hexagon1 + hexagon2 + hexagon3
# graph_hat(all, "rotated triangle")
    