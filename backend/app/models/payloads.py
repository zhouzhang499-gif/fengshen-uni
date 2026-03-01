from pydantic import BaseModel, Field, field_validator
from typing import Optional, List, Dict, Any

class ActionPayload(BaseModel):
    """
    用户动作负载模型
    用于校验 WebSocket 传入的 action 类型消息
    """
    type: str = "action"
    content: str = Field(..., max_length=500, description="用户输入的内容")
    profile: Dict[str, Any] = Field(default_factory=dict, description="角色档案")
    history: List[Dict[str, Any]] = Field(default_factory=list, description="对话历史")

    @field_validator('content')
    @classmethod
    def content_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError('输入内容不能为空')
        return v
