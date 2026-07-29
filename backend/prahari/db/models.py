"""SQLAlchemy 2.0 declarative models matching 02-TRD.md §3 column-for-column.

`Account.is_mule` and `Transaction.is_fraud_proceeds` are ground-truth labels, stored here
for training/evaluation only. They must never appear in a pydantic *response* model — see
CLAUDE.md rule 3 and tests/test_no_label_leakage.py.
"""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import Boolean, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Account(Base):
    __tablename__ = "accounts"

    account_id: Mapped[str] = mapped_column(String, primary_key=True)
    psp: Mapped[str] = mapped_column(String, nullable=False)
    handle: Mapped[str | None] = mapped_column(String, unique=True)
    display_name: Mapped[str] = mapped_column(String, nullable=False)
    opened_at: Mapped[datetime] = mapped_column(nullable=False)
    kyc_level: Mapped[str] = mapped_column(String, nullable=False)
    account_type: Mapped[str] = mapped_column(String, nullable=False)
    is_mule: Mapped[bool | None] = mapped_column(Boolean)
    mule_role: Mapped[str | None] = mapped_column(String)


class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (
        Index("idx_txn_to_ts", "to_account", "ts"),
        Index("idx_txn_from_ts", "from_account", "ts"),
    )

    txn_id: Mapped[str] = mapped_column(String, primary_key=True)
    from_account: Mapped[str] = mapped_column(ForeignKey("accounts.account_id"), nullable=False)
    to_account: Mapped[str] = mapped_column(ForeignKey("accounts.account_id"), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    ts: Mapped[datetime] = mapped_column(nullable=False)
    channel: Mapped[str] = mapped_column(String, nullable=False)
    purpose_code: Mapped[str | None] = mapped_column(String)
    is_fraud_proceeds: Mapped[bool | None] = mapped_column(Boolean)


class CounterpartyClaim(Base):
    __tablename__ = "counterparty_claims"

    claim_id: Mapped[str] = mapped_column(String, primary_key=True)
    order_ref: Mapped[str] = mapped_column(String, nullable=False)
    claimed_name: Mapped[str] = mapped_column(String, nullable=False)
    claimed_handle: Mapped[str | None] = mapped_column(String)
    expected_amount: Mapped[Decimal | None] = mapped_column(Numeric(14, 2))
    declared_purpose: Mapped[str | None] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(nullable=False)


class Assessment(Base):
    __tablename__ = "assessments"

    assessment_id: Mapped[str] = mapped_column(String, primary_key=True)
    subject_type: Mapped[str] = mapped_column(String, nullable=False)
    subject_ref: Mapped[str] = mapped_column(String, nullable=False)
    order_ref: Mapped[str | None] = mapped_column(String)
    score: Mapped[int] = mapped_column(Integer, nullable=False)
    band: Mapped[str] = mapped_column(String, nullable=False)
    reason_codes: Mapped[str] = mapped_column(Text, nullable=False)
    feature_snapshot: Mapped[str] = mapped_column(Text, nullable=False)
    model_version: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(nullable=False)


class EvidenceBundle(Base):
    __tablename__ = "evidence_bundles"

    bundle_id: Mapped[str] = mapped_column(String, primary_key=True)
    order_ref: Mapped[str] = mapped_column(String, nullable=False)
    record_hashes: Mapped[str] = mapped_column(Text, nullable=False)
    chain_hash: Mapped[str] = mapped_column(Text, nullable=False)
    signature: Mapped[str | None] = mapped_column(Text)
    generated_at: Mapped[datetime] = mapped_column(nullable=False)
    pdf_path: Mapped[str | None] = mapped_column(String)
