import os
import json
import time
from datetime import datetime
from utils import get_logger

logger = get_logger("ProjectManager")

PROJECTS_DIR = "projects"

class ProjectManager:
    def __init__(self):
        if not os.path.exists(PROJECTS_DIR):
            os.makedirs(PROJECTS_DIR)
    
    def create_project(self, topic, auto_chapters=3):
        """Create a new novel project"""
        project_id = f"novel_{int(time.time())}"
        project_dir = os.path.join(PROJECTS_DIR, project_id)
        os.makedirs(project_dir, exist_ok=True)
        
        metadata = {
            "id": project_id,
            "topic": topic,
            "created_at": datetime.now().isoformat(),
            "total_chapters": auto_chapters,
            "status": "创作中",
            "chapters": {},
            "outline": "",
            "idea": "",
            "cover_path": ""
        }
        
        self._save_metadata(project_id, metadata)
        logger.info(f"Created project: {project_id}")
        return project_id, metadata
    
    def get_project(self, project_id):
        """Load project metadata"""
        metadata_path = os.path.join(PROJECTS_DIR, project_id, "metadata.json")
        if os.path.exists(metadata_path):
            with open(metadata_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return None
    
    def list_projects(self):
        """List all projects"""
        projects = []
        if os.path.exists(PROJECTS_DIR):
            for project_id in os.listdir(PROJECTS_DIR):
                project_path = os.path.join(PROJECTS_DIR, project_id)
                if os.path.isdir(project_path):
                    metadata = self.get_project(project_id)
                    if metadata:
                        projects.append(metadata)
        return sorted(projects, key=lambda x: x['created_at'], reverse=True)
    
    def update_project(self, project_id, updates):
        """Update project metadata"""
        metadata = self.get_project(project_id)
        if metadata:
            metadata.update(updates)
            self._save_metadata(project_id, metadata)
    
    def delete_project(self, project_id):
        """Delete a project"""
        import shutil
        project_path = os.path.join(PROJECTS_DIR, project_id)
        if os.path.exists(project_path):
            shutil.rmtree(project_path)
            logger.info(f"Deleted project: {project_id}")
    
    def save_chapter(self, project_id, chapter_num, content):
        """Save chapter content"""
        if not content:
            logger.warning(f"Attempted to save empty chapter {chapter_num} for project {project_id}")
            return
            
        project_dir = os.path.join(PROJECTS_DIR, project_id)
        chapter_path = os.path.join(project_dir, f"chapter_{chapter_num}.txt")
        with open(chapter_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Update metadata
        metadata = self.get_project(project_id)
        if metadata:
            metadata['chapters'][str(chapter_num)] = {
                "path": chapter_path,
                "word_count": len(content)
            }
            self._save_metadata(project_id, metadata)
    
    def save_outline(self, project_id, outline):
        """Save outline"""
        if not outline:
            logger.warning(f"Attempted to save empty outline for project {project_id}")
            return
            
        project_dir = os.path.join(PROJECTS_DIR, project_id)
        outline_path = os.path.join(project_dir, "outline.md")
        with open(outline_path, 'w', encoding='utf-8') as f:
            f.write(outline)
        
        metadata = self.get_project(project_id)
        if metadata:
            metadata['outline'] = outline_path
            self._save_metadata(project_id, metadata)
    
    def _save_metadata(self, project_id, metadata):
        """Save project metadata"""
        project_dir = os.path.join(PROJECTS_DIR, project_id)
        metadata_path = os.path.join(project_dir, "metadata.json")
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
