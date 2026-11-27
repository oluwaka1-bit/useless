import os

class AbstractConfigProviderFactory:
    def create(self): raise NotImplementedError

class ConfigProviderFactory(AbstractConfigProviderFactory):
    def create(self): return DefaultConfigProvider()

class DefaultConfigProvider:
    """The only implementation, ever."""
    def get(self, key): return os.environ.get(key)

def get_setting(key):
    return ConfigProviderFactory().create().get(key)
