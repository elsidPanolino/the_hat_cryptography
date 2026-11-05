from generator import existing
from hat import translate

data = existing

def remove_duplicates(data):
    # Create a set to store unique coordinates
    unique_coords = set()
    # Create a new list to store valid sublists
    filtered_data = []

    for sublist in data:
        # Check if any coordinate in the sublist already exists in the unique set
        if any(coord in unique_coords for coord in sublist):
            continue  # Skip this sublist if a duplicate is found

        # Add all coordinates in the sublist to the unique set
        unique_coords.update(sublist)
        # Append the valid sublist to the filtered list
        filtered_data.append(sublist)

    return filtered_data


data = translate(data, 1)
data = translate(data, 1)
data = translate(data, 6)
data = translate(data, 6)


for sublist in data:
    print(sublist,",")


