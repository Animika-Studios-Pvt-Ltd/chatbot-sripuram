import axios from "axios";
import type { ChatResponse } from "../types/chat";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
});

export async function sendChatQuestion(
  question: string,
  conversationId?: string
): Promise<ChatResponse> {
  const { data } = await api.post<ChatResponse>("/api/chat", {
    question,
    conversation_id: conversationId,
  });
  return data;
}

export async function checkHealth(): Promise<{
  status: string;
  database_connected: boolean;
}> {
  const { data } = await api.get("/api/health");
  return data;
}
