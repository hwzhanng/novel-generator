from config import MODEL_TEXT, MODEL_FAST, api_call_with_retry
from google.genai import types
from utils import get_logger

logger = get_logger("Writer")

class Writer:
    def __init__(self):
        self.model = MODEL_TEXT # Use Pro for high quality writing

    def write_chapter(self, chapter_outline, context_summary="", chapter_num=1):
        logger.info(f"Writing chapter {chapter_num}...")
        
        system_instruction = """
        你是一名顶级网络小说作家，擅长"爽文"写作。
        
        【文笔法则：先准再美】
        1. **剪词练习**：尽量少用形容词，多用动词。把"是……的"改成具体的动作。
        2. **对话功能**：对话只干两件事——推动关系、暴露立场。废话全删。
        3. **沉浸感**：画面感强，动作描写细腻。
        4. **角色口头禅**：适当让角色说出口头禅，增加辨识度。
        
        【平台规范】
        严格遵守内容规范，不描写色情、暴力血腥、政治敏感等违禁内容。
        """

        prompt = f"""
        请根据以下细纲撰写第{chapter_num}章正文。
        
        【章节细纲】：
        {chapter_outline}
        
        【前情提要】：
        {context_summary}
        
        【写作要求】
        - **晚入场，早离场**：直接从事件核心开始，事件结束立刻切走。
        - **留钩子**：结尾必须抛出一个悬念或未完成的目标。
        - **字数控制**：本章字数控制在 3000字左右。注意！绝对不要超过 3500字，保持叙事精炼，不要注水。
        
        【输出格式要求 - 非常重要！】
        - 直接输出小说正文内容，以"# 第X章 章节标题"开头
        - 禁止输出任何说明性文字，如"这里是为您撰写的第X章"、"以下是正文"、"好的，我来写"等
        - 禁止输出任何前言、后记、创作说明或点评
        - 禁止在正文结尾添加"（本章完）"、"---"等标记
        - 只输出纯粹的小说正文，不要有任何额外内容
        """
        
        try:
            from runtime_settings import runtime_settings
            thinking_level = runtime_settings.get_thinking_level()
            temperature = runtime_settings.get_temperature()
            
            response = api_call_with_retry(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    thinking_config=types.ThinkingConfig(thinking_level=thinking_level),
                    temperature=temperature
                )
            )
            return response.text
        except Exception as e:
            logger.error(f"Error writing chapter: {e}")
            return None

    def summarize_chapter(self, chapter_content):
        prompt = f"""
        请简要总结以下章节的关键剧情点，用于作为下一章的前情提要。
        
        章节内容：
        {chapter_content[:4000]} # Balanced limit for quality summaries
        
        要求：
        1. 控制在200字以内。
        2. 包含核心转折和结尾留下的悬念。
        """
        try:
            response = api_call_with_retry(
                model=MODEL_FAST, # Use Flash for quick summarization
                contents=prompt
            )
            return response.text
        except Exception as e:
            logger.error(f"Error summarizing chapter: {e}")
            return "上章剧情回顾（自动总结失败）。"
