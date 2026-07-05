from funasr import AutoModel as FunASRModel
from utils.logger import logger

class ASREngine:
    def __init__(self, config):
        self.config = config.get_asr_config()
        self.model = None
        self.model_name = self.config.get('model', 'paraformer-zh')
        
        # 繁体转简体
        self.has_opencc = False
        try:
            import opencc
            self.converter = opencc.OpenCC('t2s')
            self.has_opencc = True
        except ImportError:
            pass
    
    def load_model(self):
        if self.model is None:
            logger.info("加载FunASR模型...")
            try:
                self.model = FunASRModel(
                    model=self.model_name,
                    model_revision=self.config.get('model_revision', 'v2.0.4'),
                    vad_model="fsmn-vad",
                    vad_model_revision="v2.0.4",
                    punc_model="ct-punc",
                    punc_model_revision="v2.0.4",
                )
                logger.info("FunASR模型加载完成")
            except Exception as e:
                logger.error(f"FunASR模型加载失败: {e}")
                self.model = None
    
    def transcribe(self, audio_path):
        if self.model is None:
            self.load_model()
        
        if self.model is None:
            return ""
        
        try:
            result = self.model.generate(input=audio_path, batch_size_s=300)
            text = result[0]["text"].strip() if result else ""
            
            if self.has_opencc:
                text = self.converter.convert(text)
            
            return text
        except Exception as e:
            logger.warning(f"ASR转写失败: {audio_path}, 错误: {e}")
            return ""
    
    def transcribe_batch(self, audio_paths):
        if self.model is None:
            self.load_model()
        
        if self.model is None:
            return {path: "" for path in audio_paths}
        
        results = {}
        for path in audio_paths:
            results[path] = self.transcribe(path)
        
        return results