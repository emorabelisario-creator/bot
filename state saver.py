import json

def save_state(data):
    with open("state.json", "w") as f:
        json.dump(data, f)