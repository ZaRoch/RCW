from sqlalchemy import String, Integer, ForeignKey, Enum, DateTime, Numeric, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db import Base
import enum

class Role(str, enum.Enum):
    agent = "agent"
    supervisor = "supervisor"
    client = "client"

class Service(str, enum.Enum):
    RIA = "RIA"
    WU = "WU"
    MG = "MG"

class Status(str, enum.Enum):
    pending = "pending"
    validated = "validated"
    canceled = "canceled"

class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    email: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    full_name: Mapped[str] = mapped_column(String(120))
    role: Mapped[Role] = mapped_column(Enum(Role), default=Role.agent)

class Client(Base):
    __tablename__ = "clients"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), index=True)
    country: Mapped[str] = mapped_column(String(2), default="CA")  # ISO2
    phone: Mapped[str | None] = mapped_column(String(30))

class ExchangeRate(Base):
    __tablename__ = "exchange_rates"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    base_currency: Mapped[str] = mapped_column(String(3))
    target_currency: Mapped[str] = mapped_column(String(3))
    rate: Mapped[float] = mapped_column(Numeric(12,6))
    applied_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), index=True)

class Transaction(Base):
    __tablename__ = "transactions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(ForeignKey("clients.id"))
    agent_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    service: Mapped[Service] = mapped_column(Enum(Service))
    amount: Mapped[float] = mapped_column(Numeric(14,2))
    currency: Mapped[str] = mapped_column(String(3), default="CAD")
    reference: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    status: Mapped[Status] = mapped_column(Enum(Status), default=Status.pending)
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), index=True)
    updated_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    client: Mapped[Client] = relationship()
    agent: Mapped[User] = relationship()

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    entity: Mapped[str] = mapped_column(String(50))       # 'transaction' etc.
    entity_id: Mapped[int] = mapped_column(Integer)
    action: Mapped[str] = mapped_column(String(50))       # created/updated/status_changed/receipt_generated
    payload: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())

class Alert(Base):
    __tablename__ = "alerts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    transaction_id: Mapped[int] = mapped_column(ForeignKey("transactions.id"))
    reason: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[DateTime] = mapped_column(DateTime, server_default=func.now())
