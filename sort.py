from graph import graph_1D_with_order

def generatelayer(layer):
    initial = [(0, 0)]
    if layer == 0:
        return initial

    axis = [(layer,0),(0,layer),(-layer,layer),(-layer,0),(0,-layer),(layer,-layer)]
    if layer == 1:
        return axis

    between = []
    adjustments = [(-1, 1), (-1, 0), (0, -1), (1, -1), (1, 0), (0, 1)]
    
    for i in range(6):
        coord = [axis[i][0],axis[i][1]]
        coord_next = [axis[(i+1)%6][0],axis[(i+1)%6][1]]      

        while coord != coord_next:
            between.append((coord[0],coord[1]))
            coord = [coord[0]+adjustments[i][0],coord[1]+adjustments[i][1]]
                
    return between


# TESTING

def is_axis(x, y):
    return x == 0 or y == 0 or y == -x
        
def is_even(num):
    if num%2 == 0:
        return True
    else:
        return False
    

def quadrant(x, y):
    if x > 0 and y >= 0:
        return 0
    
    elif x <= 0 and y > -x:
        return 1
    
    elif y > 0 and y <= -x:
        return 2
    
    elif x < 0 and y <= 0:
        return 3
    
    elif x >= 0 and y < -x:
        return 4
    
    elif y < 0 and y >= -x:
        return 5
    
def rotation(x,y,z):
    rotation_list = [3,4,5,0,1,2]
    z = (z + rotation_list[quadrant(x,y)]) % 6
    return (x,y,z)


# for i in range(layer_to_graph):
#     hex = generatelayer(i)
#     list = []
#     for i in hex:
#         for j in range(6):
#             list.append((i[0],i[1],j))
#     sort_basis.append(list)


def generate_basis(layer_to_graph = 10):
    sort_basis = []
    for i in range(layer_to_graph):  
        hex  = generatelayer(i)
        
        if i == 0:
            for j in hex:
                for k in range(6):
                    sort_basis.append((j[0],j[1],k))
            
        else:
                
            for j in hex:
                if is_axis(j[0], j[1]):
                    for k in range(2):
                        k = 1-k
                        sort_basis.append(rotation(j[0],j[1],k))
                else:
                    for k in range(3):
                        k = 2-k
                        sort_basis.append(rotation(j[0],j[1],k))
            for j in hex:
                if is_axis(j[0], j[1]):
                    for k in range(2,6):
                        sort_basis.append(rotation(j[0],j[1],k))
                
                else:
                    for k in range(3,6):
                        sort_basis.append(rotation(j[0],j[1],k))
                     
                     
    return sort_basis
                 

# def sort_data(data):
#     basis = generate_basis()
#     sorted_list = []
#     for i in basis:
#         for j in data:
#             if i in j:
#                 sorted_list.append(j)
#                 for k in j:
#                     basis.remove(k)
#                 break
#     return(sorted_list)

# def sort_data(target_list):
#     basis_list = generate_basis(6)
#     print("basis: ",basis_list)
#     print("\ntarget: ", target_list)
#     position_map = {value: index for index, value in enumerate(basis_list)}
#     sorted_target = sorted(target_list, key=lambda pair: (position_map[pair[0]], position_map[pair[1]]))
#     return sorted_target


def sort_data(data):
    basis = set(generate_basis())
    sorted_list = []
    remaining_data = data[:]

    for element in generate_basis():
        for sublist in remaining_data:
            if element in sublist:
                sorted_list.append(sublist)
                basis.difference_update(sublist)
                remaining_data.remove(sublist)
                break
            
    return sorted_list
