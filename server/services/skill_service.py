import os
import yaml
from typing import Optional

SKILLS_DIR = os.path.join(os.path.dirname(__file__), "..", "skills")

# Cache: { skill_name: { name, description, prompt_append } }
_skills_cache: dict = {}

def load_skills() -> dict:
    """加载所有 skill 定义"""
    global _skills_cache
    if _skills_cache:
        return _skills_cache

    if not os.path.isdir(SKILLS_DIR):
        return {}

    for filename in os.listdir(SKILLS_DIR):
        if filename.endswith(".yaml") or filename.endswith(".yml"):
            filepath = os.path.join(SKILLS_DIR, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    skill = yaml.safe_load(f)
                    if skill and "name" in skill:
                        _skills_cache[skill["name"]] = skill
            except Exception:
                pass

    return _skills_cache

def get_skill(name: str) -> Optional[dict]:
    """获取单个 skill"""
    skills = load_skills()
    return skills.get(name)

def list_skills() -> list[dict]:
    """列出所有 skill（不含 prompt_append）"""
    skills = load_skills()
    return [
        {"name": s["name"], "description": s.get("description", "")}
        for s in skills.values()
    ]

def parse_skill_command(message: str) -> tuple[Optional[str], str]:
    """
    解析消息中的 /skill 命令。
    返回 (skill_name, cleaned_message)
    如果消息不以 / 开头，返回 (None, message)
    """
    if not message.startswith("/"):
        return None, message

    parts = message.split(maxsplit=1)
    command = parts[0][1:]  # 去掉 /

    if command == "help":
        return "help", ""

    skill = get_skill(command)
    if skill:
        cleaned = parts[1] if len(parts) > 1 else ""
        return command, cleaned

    # Unknown command - return as-is, let AI handle it
    return None, message

def build_skill_system_prompt(active_skill: Optional[str]) -> str:
    """根据活跃 skill 构建额外的 system prompt 内容"""
    if not active_skill:
        return ""

    skill = get_skill(active_skill)
    if not skill:
        return ""

    return skill.get("prompt_append", "")
