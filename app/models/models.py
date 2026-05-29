import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum
from app.db.database import Base

class PermissionEnum(str, enum.Enum):
    view = "view"
    edit = "edit"
    admin = "admin"

class User(Base):
    __tablename__ = "users"
    __table_args__ = {'schema': 'grants_svc'}
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)

class Document(Base):
    __tablename__ = "documents"
    __table_args__ = {'schema': 'grants_svc'}
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)

class Grant(Base):
    __tablename__ = "grants"
    __table_args__ = {'schema': 'grants_svc'}
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    document_id = Column(UUID(as_uuid=True), ForeignKey("grants_svc.documents.id"), nullable=False, index=True)
    grantee_id = Column(UUID(as_uuid=True), ForeignKey("grants_svc.users.id"), nullable=False, index=True)
    creator_id = Column(UUID(as_uuid=True), ForeignKey("grants_svc.users.id"), nullable=False)
    permission = Column(Enum(PermissionEnum, name="permission_enum", schema="grants_svc"), nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    revoked_at = Column(DateTime(timezone=True), nullable=True)

    document = relationship("Document")
    grantee = relationship("User", foreign_keys=[grantee_id])
    creator = relationship("User", foreign_keys=[creator_id])
