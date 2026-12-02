from pydantic import BaseModel, Field


class Feature(BaseModel):
    name: str = Field(description="Tên chức năng, giữ nguyên cách gọi trongtài liệu")
    actor: str | None = Field(description="Ai dùng chức năng; null nếu không nêu")
    evidence: str = Field(
        description="Trích nguyên văn câu trong tài liệu nói về chức năng này"
    )


class SrsExtract(BaseModel):
    features: list[Feature]
