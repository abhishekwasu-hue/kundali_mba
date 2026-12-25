"""The table of module upload (migration 0019). The columns tagged personal drive export and deletion."""

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, LargeBinary, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from backend.app.db import PERSONAL, Base, now


class KundliUpload(Base):
    """A file the person uploaded, or the positions they typed from it, and the explanation made of them."""

    __tablename__ = "kundli_uploads"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    # encrypted; goes into the export as a file. Deferred: listing never loads the files.
    file: Mapped[bytes | None] = mapped_column(LargeBinary, deferred=True)
    file_type: Mapped[str | None] = mapped_column(String(20), info=PERSONAL)
    pages: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    data_enc: Mapped[str | None] = mapped_column(Text, info=PERSONAL)  # name, language, positions, reading
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now, info=PERSONAL)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, index=True, info=PERSONAL)  # guests only
