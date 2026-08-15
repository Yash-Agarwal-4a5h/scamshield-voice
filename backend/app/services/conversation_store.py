"""Short-lived in-memory conversation storage for the MVP only."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from ..schemas import Conversation, ConversationCreate, RiskAnalysis, TranscriptSegment


class ConversationStore:
    def __init__(self, ttl_seconds: int = 900, max_conversations: int = 100) -> None:
        self._conversations: dict[UUID, Conversation] = {}
        self._ttl_seconds = ttl_seconds
        self._max_conversations = max_conversations

    def _purge_expired(self) -> None:
        now = datetime.now(timezone.utc)
        expired = [conversation_id for conversation_id, conversation in self._conversations.items() if (now - conversation.created_at).total_seconds() >= self._ttl_seconds]
        for conversation_id in expired:
            del self._conversations[conversation_id]

    def create(self, request: ConversationCreate) -> Conversation:
        self._purge_expired()
        if len(self._conversations) >= self._max_conversations:
            oldest_id = min(self._conversations, key=lambda conversation_id: self._conversations[conversation_id].created_at)
            del self._conversations[oldest_id]
        conversation = Conversation(
            id=uuid4(),
            title=request.title,
            transcript=request.transcript,
            created_at=datetime.now(timezone.utc),
        )
        self._conversations[conversation.id] = conversation
        return conversation

    def get(self, conversation_id: UUID) -> Conversation | None:
        self._purge_expired()
        return self._conversations.get(conversation_id)

    def append_segment(self, conversation_id: UUID, segment: TranscriptSegment) -> Conversation | None:
        conversation = self.get(conversation_id)
        if conversation is None:
            return None
        if any(existing.id == segment.id for existing in conversation.transcript):
            raise ValueError("A transcript segment with this id already exists.")
        conversation.transcript.append(segment)
        return conversation

    def set_analysis(self, conversation_id: UUID, analysis: RiskAnalysis) -> Conversation | None:
        conversation = self.get(conversation_id)
        if conversation is not None:
            conversation.analysis = analysis
        return conversation
