import json
import uuid
from datetime import date
from pathlib import Path
from typing import Any, Dict, List, Optional
from google import genai
from google.genai import types
from app.config.settings import get_settings
from app.models.schemas import ChartSeries, ChatResponse, KPICard
from app.prompts.system_prompt import SYSTEM_PROMPT
from app.services import analytics_service
from app.services.database_service import execute_readonly_query
from app.validators.sql_validator import SQLValidationError, validate_sql

# File-backed conversation history (stores only role + text, no raw PII)
_CONV_FILE = Path(__file__).resolve().parents[2] / ".conversations.json"


def _load_conversations() -> Dict[str, List[Dict[str, str]]]:
    if _CONV_FILE.exists():
        try:
            return json.loads(_CONV_FILE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _save_conversations(convs: Dict[str, List[Dict[str, str]]]) -> None:
    try:
        _CONV_FILE.write_text(json.dumps(convs), encoding="utf-8")
    except Exception:
        pass


_conversations: Dict[str, List[Dict[str, str]]] = _load_conversations()


def get_conversation_history(conversation_id: str) -> List[Dict[str, str]]:
    return _conversations.get(conversation_id, [])


def create_conversation() -> str:
    cid = str(uuid.uuid4())
    _conversations[cid] = []
    _save_conversations(_conversations)
    return cid


def _run_validated_sql(sql: str) -> Dict[str, Any]:
    """Validate SQL with SQLGlot and execute read-only."""
    try:
        clean_sql = validate_sql(sql)
        rows = execute_readonly_query(clean_sql)
        return {"sql": clean_sql, "row_count": len(rows), "rows": rows[:100]}
    except SQLValidationError as exc:
        return {"error": f"SQL validation rejected: {exc}"}
    except Exception:
        return {"error": "Database query failed."}


def _build_tools() -> List[types.Tool]:
    return [
        types.Tool(
            function_declarations=[
                types.FunctionDeclaration(
                    name="get_kpi_summary",
                    description="Get core Power BI KPIs (collected revenue, fees, tax, net after fees, counts, success rate) for an optional date range.",
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "start_date": types.Schema(type=types.Type.STRING, description="YYYY-MM-DD"),
                            "end_date": types.Schema(type=types.Type.STRING, description="YYYY-MM-DD"),
                        },
                    ),
                ),
                types.FunctionDeclaration(
                    name="get_monthly_revenue",
                    description="Get monthly collected revenue, attempts, and success rate.",
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "months": types.Schema(type=types.Type.INTEGER, description="Number of recent months (default 12)"),
                        },
                    ),
                ),
                types.FunctionDeclaration(
                    name="get_payment_method_breakdown",
                    description="Get revenue, attempts, and success rate grouped by payment method (wallet, card, netbanking, upi).",
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "start_date": types.Schema(type=types.Type.STRING, description="YYYY-MM-DD"),
                            "end_date": types.Schema(type=types.Type.STRING, description="YYYY-MM-DD"),
                        },
                    ),
                ),
                types.FunctionDeclaration(
                    name="get_failure_reason_analysis",
                    description="Get top transaction failure reasons by count and failed amount.",
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "limit": types.Schema(type=types.Type.INTEGER, description="Max reasons to return"),
                            "start_date": types.Schema(type=types.Type.STRING, description="YYYY-MM-DD"),
                            "end_date": types.Schema(type=types.Type.STRING, description="YYYY-MM-DD"),
                        },
                    ),
                ),
                types.FunctionDeclaration(
                    name="run_validated_sql",
                    description="Execute a read-only PostgreSQL SELECT query against analytics.razorpay_payments for custom analytics.",
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "sql": types.Schema(type=types.Type.STRING, description="PostgreSQL SELECT query"),
                        },
                        required=["sql"],
                    ),
                ),
                types.FunctionDeclaration(
                    name="generate_chart",
                    description="Render a bar, line, or pie chart in the UI from already-retrieved data.",
                    parameters=types.Schema(
                        type=types.Type.OBJECT,
                        properties={
                            "chart_type": types.Schema(type=types.Type.STRING, description="bar, line, or pie"),
                            "title": types.Schema(type=types.Type.STRING, description="Chart title"),
                            "x_key": types.Schema(type=types.Type.STRING, description="Key for X axis / label"),
                            "y_keys": types.Schema(
                                type=types.Type.ARRAY,
                                items=types.Schema(type=types.Type.STRING),
                                description="Keys for Y axis numeric values",
                            ),
                            "data": types.Schema(
                                type=types.Type.ARRAY,
                                items=types.Schema(type=types.Type.OBJECT),
                                description="Array of data objects",
                            ),
                        },
                        required=["chart_type", "title", "x_key", "y_keys", "data"],
                    ),
                ),
            ]
        )
    ]


def _dispatch_tool(name: str, args: Dict[str, Any]) -> Any:
    if name == "get_kpi_summary":
        return analytics_service.get_kpi_summary(args.get("start_date"), args.get("end_date"))
    if name == "get_monthly_revenue":
        return analytics_service.get_monthly_revenue(int(args.get("months", 12)))
    if name == "get_payment_method_breakdown":
        return analytics_service.get_payment_method_breakdown(args.get("start_date"), args.get("end_date"))
    if name == "get_failure_reason_analysis":
        return analytics_service.get_failure_reason_analysis(
            int(args.get("limit", 10)), args.get("start_date"), args.get("end_date")
        )
    if name == "run_validated_sql":
        return _run_validated_sql(args.get("sql", ""))
    if name == "generate_chart":
        return {"status": "chart_ready"}
    return {"error": f"Unknown tool: {name}"}


def handle_chat(question: str, conversation_id: Optional[str] = None) -> ChatResponse:
    settings = get_settings()
    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    cid = conversation_id or create_conversation()
    history = _conversations.setdefault(cid, [])

    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    contents: List[types.Content] = []
    for msg in history[-10:]:
        contents.append(
            types.Content(role=msg["role"], parts=[types.Part.from_text(text=msg["text"])])
        )
    contents.append(types.Content(role="user", parts=[types.Part.from_text(text=question)]))

    dynamic_prompt = f"{SYSTEM_PROMPT}\n\nTODAY'S DATE: {date.today().isoformat()}"
    config = types.GenerateContentConfig(
        system_instruction=dynamic_prompt,
        tools=_build_tools(),
        temperature=0.1,
    )

    sql_used: Optional[str] = None
    kpi_cards: List[KPICard] = []
    chart: Optional[ChartSeries] = None

    for _ in range(8):
        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=contents,
            config=config,
        )
        candidate = response.candidates[0]
        parts = candidate.content.parts
        fn_calls = [p.function_call for p in parts if p.function_call]

        if not fn_calls:
            answer_text = response.text or "No response generated."
            history.append({"role": "user", "text": question})
            history.append({"role": "model", "text": answer_text})
            _save_conversations(_conversations)
            return ChatResponse(
                conversation_id=cid,
                answer=answer_text,
                kpi_cards=kpi_cards,
                chart=chart,
                sql_used=sql_used,
            )

        contents.append(candidate.content)
        fn_responses = []
        for fc in fn_calls:
            args = dict(fc.args) if fc.args else {}
            result = _dispatch_tool(fc.name, args)
            if fc.name == "run_validated_sql" and isinstance(result, dict):
                sql_used = result.get("sql", sql_used)
            if fc.name == "generate_chart":
                chart = ChartSeries(
                    type=args.get("chart_type", "bar"),
                    title=args.get("title", "Analytics Chart"),
                    x_key=args.get("x_key", "label"),
                    y_keys=list(args.get("y_keys", [])),
                    data=list(args.get("data", [])),
                )
            if fc.name == "get_monthly_revenue" and isinstance(result, list) and result:
                chart = ChartSeries(
                    type="bar",
                    title="Monthly Collected Revenue (INR)",
                    x_key="month",
                    y_keys=["collected_revenue"],
                    data=result,
                )
            if fc.name == "get_kpi_summary" and isinstance(result, dict):
                kpi_cards = [
                    KPICard(label="Collected Revenue", value=f"₹{result.get('collected_revenue', 0):,.2f}"),
                    KPICard(label="Net After Fees", value=f"₹{result.get('net_after_fees', 0):,.2f}"),
                    KPICard(label="Successful Payments", value=f"{int(result.get('successful_payments', 0)):,}"),
                    KPICard(label="Success Rate", value=f"{result.get('success_rate_pct', 0):.2f}%"),
                ]
            fn_responses.append(
                types.Part.from_function_response(
                    name=fc.name,
                    response={"result": json.loads(json.dumps(result, default=str))},
                )
            )
        contents.append(types.Content(role="user", parts=fn_responses))

    return ChatResponse(
        conversation_id=cid,
        answer="I could not complete the analysis within the allowed tool steps.",
        kpi_cards=kpi_cards,
        sql_used=sql_used,
    )
