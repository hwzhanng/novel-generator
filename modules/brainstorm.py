from config import MODEL_TEXT, get_config, api_call_with_retry
from utils import get_logger

logger = get_logger("Brainstormer")

class Brainstormer:
    def __init__(self):
        self.model = MODEL_TEXT

    def generate_ideas(self, topic="系统流"):
        logger.info(f"Generating ideas for topic: {topic}")
        
        prompt = f"""
        作为一名资深的中国网络小说编辑，请根据主题“{topic}”构思5个具有爆款潜质的小说创意。

        【核心法则：一句话定生死】
        每个创意必须首先包含一句核心梗概，格式如下：
        “谁（主角）想要什么（欲望），为什么是现在（契机），如果拿不到会损失什么（代价/危机）。”
        
        例子：实习律师×顶流爱豆假结婚，“三个月内必须保住名气，否则赔到破产”。

        要求：
        1. 风格：热血、爽文、节奏快、或反差萌。
        2. 结合当前热门元素（如：系统、重生、穿越、无敌流等）。
        3. 每个创意包含：
           - **一句话核心**（严格套用上述公式）
           - **标题**：吸引眼球
           - **主角设定**：简单的性格+金手指
           - **简要大纲**：故事主线
           
        请以JSON格式输出，是一个包含对象的列表。
        """

        try:
            from runtime_settings import runtime_settings
            thinking_level = runtime_settings.get_thinking_level()
            
            # Using Thinking model for better creativity if available, else standard
            response = api_call_with_retry(
                model=self.model,
                contents=prompt,
                config=get_config(thinking=True, thinking_level=thinking_level)
            )
            return response.text
        except Exception as e:
            logger.error(f"Error generating ideas: {e}")
            return None
