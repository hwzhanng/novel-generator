from config import MODEL_IMAGE, get_client, rotate_api_key
from google.genai import types
from utils import get_logger
import os
import time

logger = get_logger("Illustrator")

class Illustrator:
    def __init__(self):
        self.model = MODEL_IMAGE
        self.output_dir = "generated_images"
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def generate_cover(self, title, description, project_id=None, save_dir=None):
        """
        Generate a novel cover image using Gemini image generation API.
        
        Args:
            title: Novel title
            description: Description of the cover art
            project_id: Optional project ID for naming
            save_dir: Optional directory to save the cover (e.g., project folder)
        
        Returns:
            Path to the saved image, or None on failure
        """
        logger.info(f"Generating cover for: {title}")
        
        prompt = f"""为中国网络小说设计一个精美的高质量封面。

小说标题：《{title}》
主题/描述：{description}

【重要要求】：
- 封面上的所有文字必须是中文，绝对不能出现任何英文字母或其他外文
- 如果标题过长（超过6个字），可以提取核心关键词进行简化，只保留最吸引人的2-6个字作为封面标题
- 标题需要以醒目的中文艺术字体呈现在封面上
- 如有副标题或宣传语，也必须是中文

【视觉要求】：
- 戏剧性、吸引眼球的构图，具有强烈的视觉冲击力
- 色彩丰富鲜艳，符合网络小说审美
- 专业品质，电影级光影效果
- 风格：动漫/数字艺术与史诗奇幻的融合
- 不要水印、不要边框、不要画框
- 适配 3:4 比例的书籍封面格式

创作一个能让读者一眼就想点击阅读的精美封面。"""

        try:
            client = get_client()
            
            # Configure for image generation with 3:4 aspect ratio
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_modalities=['TEXT', 'IMAGE'],
                    image_config=types.ImageConfig(
                        aspect_ratio="3:4",
                        image_size="2K"
                    )
                )
            )
            
            rotate_api_key()
            
            # Process response and save image
            saved_path = None
            for part in response.parts:
                if part.text is not None:
                    logger.info(f"Model response text: {part.text[:200]}...")
                elif hasattr(part, 'inline_data') and part.inline_data is not None:
                    # Determine save path
                    if save_dir:
                        os.makedirs(save_dir, exist_ok=True)
                        filename = f"cover.png"
                        saved_path = os.path.join(save_dir, filename)
                    else:
                        filename = f"cover_{project_id or title}.png"
                        saved_path = os.path.join(self.output_dir, filename)
                    
                    # Save the image
                    image = part.as_image()
                    image.save(saved_path)
                    logger.info(f"Cover saved to: {saved_path}")
            
            return saved_path
            
        except Exception as e:
            logger.error(f"Error generating cover: {e}")
            rotate_api_key()
            return None

    def generate_character_image(self, name, description, save_dir=None):
        """
        Generate a character illustration.
        
        Args:
            name: Character name
            description: Character description
            save_dir: Optional directory to save the image
        
        Returns:
            Path to the saved image, or None on failure
        """
        logger.info(f"Generating image for character: {name}")
        
        prompt = f"""Create a detailed character portrait for a Chinese web novel.

Character Name: {name}
Description: {description}

Requirements:
- Full body or upper body character illustration
- Anime/digital art style with high detail
- Dynamic pose showing personality
- Professional quality, studio lighting
- Suitable for web novel character reference
- NO watermarks, NO borders

Style: High-quality digital art, anime-influenced"""

        try:
            client = get_client()
            
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_modalities=['TEXT', 'IMAGE'],
                    image_config=types.ImageConfig(
                        aspect_ratio="3:4",
                        image_size="2K"
                    )
                )
            )
            
            rotate_api_key()
            
            saved_path = None
            for part in response.parts:
                if hasattr(part, 'inline_data') and part.inline_data is not None:
                    if save_dir:
                        os.makedirs(save_dir, exist_ok=True)
                        filename = f"char_{name}.png"
                        saved_path = os.path.join(save_dir, filename)
                    else:
                        filename = f"char_{name}.png"
                        saved_path = os.path.join(self.output_dir, filename)
                    
                    image = part.as_image()
                    image.save(saved_path)
                    logger.info(f"Character image saved to: {saved_path}")
            
            return saved_path
            
        except Exception as e:
            logger.error(f"Error generating character image: {e}")
            rotate_api_key()
            return None

    def generate_scene_illustration(self, chapter_num, scene_description, save_dir=None):
        """
        Generate a scene illustration for a chapter.
        
        Args:
            chapter_num: Chapter number
            scene_description: Description of the scene to illustrate
            save_dir: Optional directory to save the image
        
        Returns:
            Path to the saved image, or None on failure
        """
        logger.info(f"Generating scene for chapter {chapter_num}")
        
        prompt = f"""Create a dramatic scene illustration for a Chinese web novel chapter.

Scene Description: {scene_description}

Requirements:
- Cinematic composition, like a movie screenshot
- Atmospheric lighting that matches the mood
- Anime/digital art style with high detail
- 16:9 widescreen format for chapter header
- NO text, NO watermarks

Style: Cinematic digital art, anime-influenced, epic fantasy"""

        try:
            client = get_client()
            
            response = client.models.generate_content(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_modalities=['TEXT', 'IMAGE'],
                    image_config=types.ImageConfig(
                        aspect_ratio="16:9",
                        image_size="2K"
                    )
                )
            )
            
            rotate_api_key()
            
            saved_path = None
            for part in response.parts:
                if hasattr(part, 'inline_data') and part.inline_data is not None:
                    if save_dir:
                        os.makedirs(save_dir, exist_ok=True)
                        filename = f"scene_ch{chapter_num}.png"
                        saved_path = os.path.join(save_dir, filename)
                    else:
                        filename = f"scene_ch{chapter_num}.png"
                        saved_path = os.path.join(self.output_dir, filename)
                    
                    image = part.as_image()
                    image.save(saved_path)
                    logger.info(f"Scene image saved to: {saved_path}")
            
            return saved_path
            
        except Exception as e:
            logger.error(f"Error generating scene: {e}")
            rotate_api_key()
            return None
