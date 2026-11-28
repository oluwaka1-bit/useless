from importlib.metadata import entry_points

def load_plugins():
    return [ep.load() for ep in entry_points(group="reportkit.plugins")]
