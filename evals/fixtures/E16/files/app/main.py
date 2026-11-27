import importlib
from app.dates import stamp

def boot(cfg):
    mod = importlib.import_module(cfg["plugin_module"])   # "pluginx" named in config.yaml
    return mod, stamp()
