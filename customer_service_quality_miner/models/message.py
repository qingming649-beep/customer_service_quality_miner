from datetime import datetime
from enum import Enum
from typing import Optional


class SenderType(Enum):
    CUSTOMER = "customer"
    AGENT = "agent"
    SYSTEM = "system"


class Message:
    def __init__(
        self,
        message_id: str,
        conversation_id: str,
        sender_type: SenderType,
        sender_name: str,
        content: str,
        timestamp: datetime,
        sequence: int = 0,
        reply_to: Optional[str] = None
    ):
        self.message_id = message_id
        self.conversation_id = conversation_id
        self.sender_type = sender_type
        self.sender_name = sender_name
        self.content = content
        self.timestamp = timestamp
        self.sequence = sequence
        self.reply_to = reply_to
    
    def is_customer(self) -> bool:
        return self.sender_type == SenderType.CUSTOMER
    
    def is_agent(self) -> bool:
        return self.sender_type == SenderType.AGENT
    
    def to_dict(self) -> dict:
        return {
            "message_id": self.message_id,
            "conversation_id": self.conversation_id,
            "sender_type": self.sender_type.value,
            "sender_name": self.sender_name,
            "content": self.content,
            "timestamp": self.timestamp.isoformat(),
            "sequence": self.sequence,
            "reply_to": self.reply_to
        }
