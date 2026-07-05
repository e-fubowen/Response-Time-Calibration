from utils.logger import logger
from utils.config_loader import ConfigLoader

class InteractionPairer:
    def __init__(self, config):
        self.config = config.get_pairing_config()
        self.min_gap = self.config.get('min_gap', 0.1)
        self.max_wait = self.config.get('max_wait', 10.0)
        
        self.wakeup_keywords = self.config.get('wakeup_keywords', [])
        self.exit_keywords = self.config.get('exit_keywords', [])
        self.clarification_keywords = self.config.get('clarification_keywords', [])
    
    def is_wakeup(self, text):
        if not text:
            return False
        return any(kw in text for kw in self.wakeup_keywords)
    
    def is_exit(self, text):
        if not text:
            return False
        return any(kw in text for kw in self.exit_keywords)
    
    def contains_clarification(self, text):
        if not text:
            return False
        return any(kw in text for kw in self.clarification_keywords)
    
    def pair_interactions(self, classified_segments):
        logger.info("开始智能配对交互...")
        
        pairs = []
        current_round = 0
        i = 0
        
        while i < len(classified_segments):
            seg = classified_segments[i]
            
            if seg.get('type') == 'user':
                text = seg.get('text', '')
                
                # 检查是否是唤醒词
                if self.is_wakeup(text):
                    wakeup_pair = self.find_wakeup_response(classified_segments, i)
                    if wakeup_pair:
                        pairs.append({
                            'type': 'wakeup',
                            'round': current_round,
                            **wakeup_pair
                        })
                        i = wakeup_pair['tts_index'] + 1
                        current_round += 1
                        continue
                
                # 查找查询回应
                elif not self.is_exit(text):
                    query_pair = self.find_query_response(classified_segments, i)
                    if query_pair:
                        pairs.append({
                            'type': 'query',
                            'round': current_round,
                            **query_pair
                        })
                        i = query_pair['tts_index'] + 1
                        # 如果TTS包含澄清问题，不增加round
                        if not self.contains_clarification(query_pair['tts_text']):
                            current_round += 1
                    else:
                        i += 1
                else:
                    i += 1
            else:
                i += 1
        
        logger.info(f"成功配对 {len(pairs)} 个交互")
        
        wakeup_count = sum(1 for p in pairs if p['type'] == 'wakeup')
        query_count = sum(1 for p in pairs if p['type'] == 'query')
        logger.info(f"配对统计: 唤醒={wakeup_count}, 查询={query_count}")
        
        return pairs
    
    def find_wakeup_response(self, segments, user_idx):
        user_seg = segments[user_idx]
        
        # 使用精确的onset时间
        user_end = user_seg.get('onset_time', user_seg['start']) + user_seg.get('duration', user_seg['end'] - user_seg['start'])
        
        for j in range(user_idx + 1, len(segments)):
            tts_seg = segments[j]
            
            # 超时检查
            tts_onset = tts_seg.get('onset_time', tts_seg['start'])
            if tts_onset - user_end > self.max_wait:
                break
            
            # 查找TTS回应（可以是任何TTS，不限制关键词）
            if tts_seg.get('type') == 'tts' and tts_onset - user_end >= self.min_gap:
                response_time = tts_onset - user_end
                
                return {
                    'user_seg': user_seg,
                    'tts_seg': tts_seg,
                    'tts_index': j,
                    'response_time': response_time,
                    'user_text': user_seg.get('text', ''),
                    'tts_text': tts_seg.get('text', '')
                }
        
        return None
    
    def find_query_response(self, segments, user_idx):
        user_seg = segments[user_idx]
        
        # 使用精确的onset时间
        user_end = user_seg.get('onset_time', user_seg['start']) + user_seg.get('duration', user_seg['end'] - user_seg['start'])
        
        for j in range(user_idx + 1, len(segments)):
            tts_seg = segments[j]
            
            # 超时检查
            tts_onset = tts_seg.get('onset_time', tts_seg['start'])
            if tts_onset - user_end > self.max_wait:
                break
            
            # 查找TTS回应
            if (tts_seg.get('type') == 'tts' and 
                tts_onset - user_end >= self.min_gap):
                
                response_time = tts_onset - user_end
                
                return {
                    'user_seg': user_seg,
                    'tts_seg': tts_seg,
                    'tts_index': j,
                    'response_time': response_time,
                    'user_text': user_seg.get('text', ''),
                    'tts_text': tts_seg.get('text', '')
                }
        
        return None