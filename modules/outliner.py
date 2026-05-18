from config import MODEL_TEXT, get_config, api_call_with_retry
from utils import get_logger

logger = get_logger("Outliner")

class Outliner:
    def __init__(self):
        self.model = MODEL_TEXT

    def generate_global_outline(self, idea, total_chapters=50):
        logger.info("Generating global outline...")
        prompt = f"""
        基于以下小说创意，创作一份{total_chapters}章的长篇小说大纲。
        
        小说创意：
        {idea}
        
        【核心架构：三小时骨架法】
        请将故事粗暴地划分为五个阶段，每个阶段要有明确的动作和转折：
        1. **开局出手**（前10%）：主角立刻做事，遭遇困境。
        2. **第一次转折**（10%-30%）：事态升级，初步胜利或挫折。
        3. **半程危机**（30%-60%）：最大的困难出现，不得不面对。
        4. **摊牌与大崩裂**（60%-90%）：真相大白，最终决战前的至暗时刻。
        5. **收束**（90%-100%）：解决一切，留下余韵。

        【人物卡设计（不要简历，要人性）】
        为主角和主要配角设计人物卡，包含：
        - 欲望（想要什么）
        - 缺点（致命弱点）
        - 反差（外表vs内心）
        - 口头禅（增加辨识度）
        - 心软点（让读者共情的地方）

        要求：
        1. 输出包含【人物小传】和【分章大纲】两部分。
        2. 分章大纲要列出卷名、章名及每章的一句话剧情简介。
        3. 节奏把控：开篇三章必须有强烈的冲突和钩子。
        """
        
        
        try:
            from runtime_settings import runtime_settings
            thinking_level = runtime_settings.get_thinking_level()
            
            response = api_call_with_retry(
                model=self.model,
                contents=prompt,
                config=get_config(thinking=True, thinking_level=thinking_level)
            )
            return response.text
        except Exception as e:
            logger.error(f"Error generating global outline: {e}")
            return None

    def generate_chapter_outline(self, global_outline, chapter_num, context_summary=""):
        logger.info(f"Generating outline for chapter {chapter_num}...")
        
        # Limit input length to prevent server timeout (conservative limits for quality)
        outline_excerpt = global_outline[:6000] if len(global_outline) > 6000 else global_outline
        context_excerpt = context_summary[:2500] if len(context_summary) > 2500 else context_summary
        
        prompt = f"""
        你是专业网文作者。请根据以下总大纲和前情提要，为第{chapter_num}章写一份详细的细纲。
        
        总大纲片段（相关部分）：
        {outline_excerpt}
        
        前情提要：
        {context_excerpt}
        
        【章节法则：最小战斗单位】
        每一章必须推进主线。若没有，删。
        请严格遵守“三件事”结构：
        1. **晚入场**：不要铺垫，直接从事件发生（如“手落在门把上”）开始。
        2. **早离场**：事情刚解决立刻切走，不拖泥带水。
        3. **留钩子**：末尾抛一个未完成目标或新麻烦，引诱读者点开下一章。

        要求：
        1. 细化到场景（Scene）：包含时间、地点、人物、发生什么事。
        2. 字数预期：本章正文目标为 3000 字，请据此规划场景。
        3. 简洁明了，不要过度描述。
        4. 直接输出细纲内容，禁止输出"好的"、"以下是细纲"等说明性文字。
        """
        
        try:
            from runtime_settings import runtime_settings
            thinking_level = runtime_settings.get_thinking_level()
            
            response = api_call_with_retry(
                model=self.model,
                contents=prompt,
                config=get_config(thinking=True, thinking_level=thinking_level)
            )
            return response.text
        except Exception as e:
            logger.error(f"Error generating chapter outline: {e}")
            return None
