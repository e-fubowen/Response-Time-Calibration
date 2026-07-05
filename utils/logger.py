import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler

class Logger:
    _instance = None
    _logger = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def get_logger(self, name='VoiceAnalyzer', log_dir='logs', log_level='INFO'):
        if self._logger is None:
            self._logger = logging.getLogger(name)
            self._logger.setLevel(getattr(logging, log_level.upper()))
            
            if not self._logger.handlers:
                os.makedirs(log_dir, exist_ok=True)
                
                console_handler = logging.StreamHandler()
                console_handler.setLevel(logging.INFO)
                
                log_file = os.path.join(log_dir, f'{name}_{datetime.now().strftime("%Y%m%d")}.log')
                file_handler = RotatingFileHandler(
                    log_file, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
                )
                file_handler.setLevel(logging.DEBUG)
                
                formatter = logging.Formatter(
                    '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                    datefmt='%Y-%m-%d %H:%M:%S'
                )
                console_handler.setFormatter(formatter)
                file_handler.setFormatter(formatter)
                
                self._logger.addHandler(console_handler)
                self._logger.addHandler(file_handler)
        
        return self._logger

logger = Logger().get_logger()