"""
  Wumpus World

  Class Attribute:
    SIZE = 4

  Public Attributes:
    observation -> the player's current perception as a list
      Order: [Stench, Breeze, Glitter, Bump, Scream]

    moves -> a list of the moves taken so far. First move is at index 0

    facing -> the players facing as an (x, y) tuple
    Facing (0, 1) -> up
      1, 0 === "right"
      0, 1 === "up"
      -1, 0 === "left"
      0, -1 === "down"

    player_loc  -> the players location as an (x, y) tuple

    start_loc   -> player starting location (1, 1)

    has_gold    -> True/False

    ammo        -> 1 or 0

    You should only need these attributes.

    Possible Actions: "forward", "left", "right", "grab", "climb", "shoot"
"""

from wumpus import WumpusWorld
from random import choice

# TODO: 
# store our observations 
##XX use dictionary to store square-> observation pairs
# Query saftey of other rooms
#X store a list of safe rooms 
#X store possible location of wumpus if found
#X store possible locations of pits
# Store queue of future actions
#### find closest safe room
#### generate actions to get to safe room 
# store possible gold locations


observations = dict()
safe_rooms = {(1,1)}
possible_wumpus_loc = set()
possible_pit_loc = set()
# set of every location in grid
possible_gold = set((i, j) for i in range(1, 5) for j in range(1,5))
action_queue = list()
target_square = None




STENCH = 0
BREEZE = 1
GLITTER = 2
RIGHT = (1, 0)
LEFT = (-1, 0)
UP = (0, 1)
DOWN = (0, -1)


def distance(a: tuple, b: tuple) -> int: 
    return abs(a[0] - b[0]) + abs(a[1] - b[1])
    
def adjacent_rooms(loc: tuple) -> set: 
    room_list = set()
    x = loc[0]
    y = loc[1]
    if x - 1 > 0: 
        room_list.add((x - 1, y))
    if x + 1 < 5: 
        room_list.add((x + 1, y)) 
    if y - 1 > 0: 
        room_list.add((x, y - 1))
    if y + 1 < 5: 
        room_list.add((x, y + 1)) 

    return room_list

def choose_closest_safe_room(world: WumpusWorld) -> tuple:
    candidates = safe_rooms.difference(set(observations.keys()))

    return min(candidates, key = lambda x: distance(world.player_loc, x))

def find_path(room1: tuple, room2: tuple) -> list[tuple]: 
    global safe_rooms

    paths = [[room1]]
    
    while True: 
        cur_path = paths.pop()

        for room in adjacent_rooms(cur_path[-1]).intersection(safe_rooms): 
            new_path = cur_path.copy()
            new_path.append(room)

            if room == room2:
                return new_path
            else: 
              paths.append(cur_path.append(new_path))

def tuple_subtraction(a: tuple, b: tuple) -> tuple: 
    return (a[0] - b[0], a[1] - b[1])

def get_turns(old: tuple, new: tuple) -> list: 
    if old == (UP):
        if new == (DOWN): 
          return ['right', 'right']
        elif new == (RIGHT): 
            return ['right']
        elif new == (LEFT):
            return ['left']
        elif new == (UP): 
            return []
        else: 
            raise Exception("What is that direction!")
        
    if old == (RIGHT):
        if new == (DOWN): 
          return ['right']
        elif new == (RIGHT): 
            return []
        elif new == (LEFT):
            return ['left', 'left']
        elif new == (UP): 
            return ['left']
        else: 
            raise Exception("What is that direction!")
    
    if old == (DOWN):
        if new == (DOWN): 
          return []
        elif new == (RIGHT): 
            return ['left']
        elif new == (LEFT):
            return ['right']
        elif new == (UP): 
            return ['right', 'right']
        else: 
            raise Exception("What is that direction!")
        
    if old == (LEFT):
        if new == (DOWN): 
          return ['left']
        elif new == (RIGHT): 
            return ['left', 'left']
        elif new == (LEFT):
            return []
        elif new == (UP): 
            return ['right'] 
        else: 
            raise Exception("What is that direction!")

def list_actions_to_square(world: WumpusWorld, target_square: tuple) -> list:
    path_to_target = find_path(world.player_loc, target_square)

    action_list = []
    old_facing = world.facing

    for i in range(0, len(path_to_target) - 1): 
        
        new_facing = tuple_subtraction(path_to_target[i+1], path_to_target[i])
        new_turns = get_turns(old_facing, new_facing)
        old_facing = new_facing
        action_list.extend(new_turns)
        action_list.append("forward")

    return action_list

def pick_move(world: WumpusWorld) -> str:
    global safe_rooms
    global possible_wumpus_loc
    global possible_pit_loc
    global target_square
    global action_queue


    observations[world.player_loc] = world.observation
    adj = adjacent_rooms(world.player_loc)

    if world.has_gold and world.player_loc == (1, 1): 
        return "climb"

    if world.observation[GLITTER] == ('Glitter'): 
        return "grab"
    else: 
        if world.player_loc in possible_gold:
            possible_gold.remove(world.player_loc)
        
        
    # if breeze and stink are not in percepts, all adjacent rooms are safe
    if world.observation[STENCH] and world.observation[BREEZE]: 
      safe_rooms = safe_rooms.union(adj)
      # remove adjacent rooms from wumpus list and remove adjacnet rooms from pit list
      possible_wumpus_loc.difference_update(adj)
      possible_pit_loc.difference_update(adj)
    elif world.observation[STENCH] == "Stench": 
        possible_wumpus_loc = possible_wumpus_loc.union(adj.difference(safe_rooms))
    elif world.observation[BREEZE] == 'Breeze':
       possible_pit_loc = possible_pit_loc.union(adj.difference(safe_rooms))

    # if we have gold set target square to (1,1)
    # pick target square 
    if len(action_queue) == 0 and not target_square: 
        if world.has_gold:
            target_square = (1, 1)
        else: 
            target_square = choose_closest_safe_room(world)
            action_queue = list_actions_to_square(world, target_square)
    else: 
        target_square = None


    return choice(["forward", "left", "right", "grab", "climb", "shoot"])