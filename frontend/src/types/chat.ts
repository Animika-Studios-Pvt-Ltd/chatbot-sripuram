export interface KPICard {
  label: string;
  value: string;
  subtext?: string;
}

export interface ChartSeries {
  type: "line" | "bar" | "pie";
  title: string;
  x_key: string;
  y_keys: string[];
  data: Record<string, unknown>[];
}

export interface TableData {
  columns: string[];
  rows: Record<string, unknown>[];
}

export interface ChatResponse {
  conversation_id: string;
  answer: string;
  reporting_period?: string;
  applied_filters?: string[];
  kpi_cards: KPICard[];
  table?: TableData;
  chart?: ChartSeries;
  sql_used?: string;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  response?: ChatResponse;
  error?: string;
}
