from datetime import datetime
from typing import List, Optional
from .message import Message, SenderType


class Conversation:
    def __init__(
        self,
        conversation_id: str,
        messages: List[Message],
        session_start: datetime,
        session_end: Optional[datetime] = None,
        customer_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        channel: str = "unknown"
    ):
        self.conversation_id = conversation_id
        self.messages = sorted(messages, key=lambda m: m.timestamp)
        self.session_start = session_start
        self.session_end = session_end
        self.customer_id = customer_id
        self.agent_id = agent_id
        self.channel = channel
        
        self._update_sequence_numbers()
    
    def _update_sequence_numbers(self):
        for idx, msg in enumerate(self.messages):
            msg.sequence = idx
    
    def add_message(self, message: Message):
        self.messages.append(message)
        self.messages = sorted(self.messages, key=lambda m: m.timestamp)
        self._update_sequence_numbers()
    
    def get_customer_messages(self) -> List[Message]:
        return [m for m in self.messages if m.is_customer()]
    
    def get_agent_messages(self) -> List[Message]:
        return [m for m in self.messages if m.is_agent()]
    
    def get_message_pairs(self) -> List[tuple]:
        pairs = []
        customer_msg = None
        
        for msg in self.messages:
            if msg.is_customer():
                if customer_msg is not None:
                    pairs.append((customer_msg, None))
                customer_msg = msg
            elif msg.is_agent() and customer_msg is not None:
                pairs.append((customer_msg, msg))
                customer_msg = None
        
        if customer_msg is not None:
            pairs.append((customer_msg, None))
        
        return pairs
    
    def get_duration_seconds(self) -> float:
        if self.session_end is None:
            return 0.0
        return (self.session_end - self.session_start).total_seconds()
    
    def to_dict(self) -> dict:
        return {
            "conversation_id": self.conversation_id,
            "messages": [m.to_dict() for m in self.messages],
            "session_start": self.session_start.isoformat(),
            "session_end": self.session_end.isoformat() if self.session_end else None,
            "customer_id": self.customer_id,
            "agent_id": self.agent_id,
            "channel": self.channel,
            "duration_seconds": self.get_duration_seconds()
        }
