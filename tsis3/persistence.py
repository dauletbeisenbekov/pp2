import json, os

SETTINGS_FILE = "settings.json"
LEADERBOARD_FILE = "leaderboard.json"
DEFAULT = {"sound":True,"car_color":"red","difficulty":"medium"}

def load_settings():
    if not os.path.exists(SETTINGS_FILE):
        save_settings(DEFAULT)
        return DEFAULT.copy()
    try:
        with open(SETTINGS_FILE) as f: data = json.load(f)
        for k,v in DEFAULT.items():
            if k not in data: data[k] = v
        return data
    except: return DEFAULT.copy()

def save_settings(s):
    with open(SETTINGS_FILE,"w") as f: json.dump(s,f,indent=4)

def load_leaderboard():
    if not os.path.exists(LEADERBOARD_FILE): return []
    try:
        with open(LEADERBOARD_FILE) as f: return json.load(f)
    except: return []

def save_leaderboard(lb):
    with open(LEADERBOARD_FILE,"w") as f: json.dump(lb,f,indent=4)