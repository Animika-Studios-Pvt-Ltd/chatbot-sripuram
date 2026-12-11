from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    conversation_id: Optional[str] = Field(default=None, max_length=64)


class KPICard(BaseModel):
    label: str
    value: str
    subtext: Optional[str] = None


class ChartSeries(BaseModel):
    type: str = Field(..., description="line | bar | pie")
    title: str
    x_key: str
    y_keys: List[str]
    data: List[Dict[str, Any]]


class TableData(BaseModel):
    columns: List[str]
    rows: List[Dict[str, Any]]


class ChatResponse(BaseModel):
    conversation_id: str
    answer: str
    reporting_period: Optional[str] = None
    applied_filters: Optional[List[str]] = None
    kpi_cards: List[KPICard] = Field(default_factory=list)
    table: Optional[TableData] = None
    chart: Optional[ChartSeries] = None
    sql_used: Optional[str] = None


class HealthResponse(BaseModel):
    status: str
    environment: str
    database_connected: bool
