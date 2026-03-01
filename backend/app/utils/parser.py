import re
import json
from typing import Optional, Dict, Any
from app.core.logger import logger

class ResponseParser:
    """
    Robust parser for extracting JSON data from AI (DeepSeek) responses.
    Supports multiple formats:
    1. <data>...</data> XML wrapper (Preferred)
    2. ```json ... ``` Markdown block
    3. Raw JSON object check
    """

    # [P2-#16] 允许的状态字段白名单，过滤 AI 注入的未知字段
    ALLOWED_KEYS = {
        "suggestions", "stat_changes", "time_passed", "new_items",
        "realm_change", "mood", "npc_updates", "world_flags_add",
        "world_log_add", "equip_item", "unequip_item",
        "divergence_change", "memory"
    }

    @staticmethod
    def sanitize(data: dict) -> dict:
        """过滤未知字段，只保留白名单中的键"""
        unknown = set(data.keys()) - ResponseParser.ALLOWED_KEYS
        if unknown:
            logger.warning(f"[Parser] 过滤未知字段: {unknown}")
        return {k: v for k, v in data.items() if k in ResponseParser.ALLOWED_KEYS}

    @staticmethod
    def extract_json(text: str) -> Optional[Dict[str, Any]]:
        if not text:
            return None

        # Strategy 1: XML <data> tag (Most reliable based on System Prompt)
        data_match = re.search(r"<data>(.*?)</data>", text, re.DOTALL)
        if data_match:
            try:
                content = data_match.group(1).strip()
                return ResponseParser._parse_json_string(content)
            except Exception as e:
                logger.warning(f"Strategy 1 (XML) failed: {e}")

        # Strategy 2: Markdown Code Block
        code_match = re.search(r"```json\s*(.*?)\s*```", text, re.DOTALL)
        if code_match:
            try:
                content = code_match.group(1).strip()
                return ResponseParser._parse_json_string(content)
            except Exception as e:
                logger.warning(f"Strategy 2 (Markdown) failed: {e}")

        # Strategy 3: Heuristic Search for JSON Object
        # 查找最外层 JSON 对象，并验证其结构有效性
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        
        if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
            try:
                content = text[start_idx : end_idx + 1]
                result = ResponseParser._parse_json_string(content)
                # 验证结果是有效的 dict 且包含至少一个键值对 (排除叙事文本误匹配)
                if isinstance(result, dict) and len(result) > 0:
                    return result
                logger.warning("Strategy 3: Parsed object is empty, skipping")
            except Exception as e:
                logger.warning(f"Strategy 3 (Raw Search) failed: {e}")
        
        return None

    @staticmethod
    def _parse_json_string(json_str: str) -> Dict[str, Any]:
        """
        Parses a string as JSON. 
        Can be extended to handle common AI JSON syntax errors (e.g. trailing commas).
        """
        # remove potential trailing commas before } or ] which are invalid in std JSON but common in AI
        # Simple regex for trailing commas: ,(\s*[}\]]) -> \1
        cleaned = re.sub(r",(\s*[}\]])", r"\1", json_str)
        return json.loads(cleaned)
