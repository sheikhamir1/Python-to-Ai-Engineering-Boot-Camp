from sqlalchemy.orm import Mapped , mapped_column
from sqlalchemy import String , Text
from genai_app.database import Base

class ChatRecord(Base):
    __tablename__ = "chat_records"

    id:Mapped[int] = mapped_column(primary_key=True, index=True)
    user_prompt:Mapped[str] = mapped_column(Text)
    ai_response:Mapped[str] = mapped_column(Text)
    model_used:Mapped[str] = mapped_column(String(50))
    tokens_used:Mapped[int] = mapped_column(default=0)




