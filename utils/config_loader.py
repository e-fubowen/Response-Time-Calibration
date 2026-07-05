import yaml
import os

class ConfigLoader:
    def __init__(self, config_path=None):
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'default.yaml')
        
        self.config = self.load_config(config_path)
    
    def load_config(self, config_path):
        with open(config_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def get(self, key_path, default=None):
        keys = key_path.split('.')
        value = self.config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value
    
    def get_vad_config(self):
        return self.config.get('vad', {})
    
    def get_classification_config(self):
        return self.config.get('classification', {})
    
    def get_onset_config(self):
        return self.config.get('onset_detection', {})
    
    def get_pairing_config(self):
        return self.config.get('pairing', {})
    
    def get_asr_config(self):
        return self.config.get('asr', {})
    
    def get_output_config(self):
        return self.config.get('output', {})
    
    def get_processing_config(self):
        return self.config.get('processing', {})