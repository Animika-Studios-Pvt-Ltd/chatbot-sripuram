import { useState } from "react";
import { Send, Trash2, Loader2 } from "lucide-react";
import { sendChatQuestion } from "../../services/api";
import type { ChatMessage } from "../../types/chat";
import { KPICards } from "../Dashboard/KPICards";
import { AnalyticsChart } from "../Charts/AnalyticsChart";

function FormattedText({ text }: { text: string }) {
  const paragraphs = text.split(/\n{2,}/);
  return (
    <div className="space-y-3 leading-relaxed">
      {paragraphs.map((para, idx) => {
        const parts = para.split(/(\*\*[^*]+\*\*)/g);
        return (
          <p key={idx} className="whitespace-pre-line">
            {parts.map((part, i) =>
              part.startsWith("**") && part.endsWith("**") ? (
                <strong key={i} className="font-semibold text-slate-950">
                  {part.slice(2, -2)}
                </strong>
              ) : (
                part
              )
            )}
          </p>
        );
      })}
    </div>
  );
}

const SUGGESTED_QUESTIONS = [
  "What is my total captured revenue?",
  "Show the monthly revenue trend",
  "Compare UPI, card, wallet, and netbanking",
  "What are the most common failure reasons?",
  "What is the overall success rate and net after fees?",
];

export function ChatInterface() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [conversationId, setConversationId] = useState<string | undefined>();
  const [loading, setLoading] = useState(false);

  const handleSend = async (text?: string) => {
    const question = (text ?? input).trim();
    if (!question || loading) return;

    const userMsg: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: question,
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const res = await sendChatQuestion(question, conversationId);
      setConversationId(res.conversation_id);
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: res.answer,
          response: res,
        },
      ]);
    } catch {
      setMessages((prev) => [
        ...prev,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          content: "",
          error:
            "Failed to get analytics response. Please check your connection and try again.",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const clearChat = () => {
    setMessages([]);
    setConversationId(undefined);
  };

  return (
    <div className="mx-auto flex h-screen max-w-5xl flex-col px-4 py-4">
      <header className="flex items-center justify-between rounded-2xl border border-[#E5DDD0] bg-white px-5 py-3 shadow-xs">
        <div>
          <h1 className="text-xl font-semibold text-[#7A1C24]">
            Transaction performance
          </h1>
        </div>
        <div className="flex items-center gap-3">
          {messages.length > 0 && (
            <button
              onClick={clearChat}
              className="flex items-center gap-1.5 rounded-lg border border-[#E5DDD0] bg-[#FBF8F3] px-3 py-1.5 text-xs font-medium text-[#7A1C24] hover:bg-[#F2EAE0]"
            >
              <Trash2 className="h-3.5 w-3.5" />
              Clear
            </button>
          )}
          <img
            src="/sripuram-logo.webp"
            alt="Sripuram"
            className="h-9 w-auto object-contain"
          />
        </div>
      </header>

      <div className="flex-1 space-y-4 overflow-y-auto py-4">
        {messages.length === 0 && (
          <div className="mt-10 rounded-2xl border border-[#E5DDD0] bg-white p-8 text-center shadow-xs">
            <p className="text-sm font-medium text-[#7A1C24]">
              Ask any question about your Razorpay transactions
            </p>
            <div className="mt-4 flex flex-wrap justify-center gap-2">
              {SUGGESTED_QUESTIONS.map((q) => (
                <button
                  key={q}
                  onClick={() => handleSend(q)}
                  className="rounded-full border border-[#E5DDD0] bg-[#FBF8F3] px-3.5 py-1.5 text-xs font-medium text-slate-700 hover:border-[#17A39B] hover:bg-[#17A39B]/10 hover:text-[#0f766e]"
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex ${
              msg.role === "user" ? "justify-end" : "justify-start"
            }`}
          >
            <div
              className={`max-w-3xl rounded-2xl px-4 py-3 text-sm shadow-xs ${
                msg.role === "user"
                  ? "bg-[#7A1C24] text-white"
                  : "border border-[#E5DDD0] bg-white text-slate-800"
              }`}
            >
              {msg.error ? (
                <p className="text-rose-600">{msg.error}</p>
              ) : (
                <>
                  {msg.role === "user" ? (
                    <p className="whitespace-pre-wrap leading-relaxed">
                      {msg.content}
                    </p>
                  ) : (
                    <FormattedText text={msg.content} />
                  )}
                  {msg.response?.kpi_cards && (
                    <KPICards cards={msg.response.kpi_cards} />
                  )}
                  {msg.response?.chart && (
                    <AnalyticsChart chart={msg.response.chart} />
                  )}
                </>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div className="flex items-center gap-2 text-xs text-[#7A1C24]">
            <Loader2 className="h-4 w-4 animate-spin text-[#17A39B]" />
            Analyzing transaction data...
          </div>
        )}
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          handleSend();
        }}
        className="flex gap-2 rounded-2xl border border-[#E5DDD0] bg-white p-2 shadow-xs"
      >
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask about revenue, success rate, refunds, or payment methods..."
          className="flex-1 rounded-xl bg-[#FBF8F3] px-4 py-2.5 text-sm text-slate-900 placeholder-slate-400 focus:outline-none focus:ring-2 focus:ring-[#17A39B]/40"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="flex items-center gap-1.5 rounded-xl bg-[#7A1C24] px-4 py-2.5 text-sm font-medium text-white hover:bg-[#61151c] disabled:opacity-50"
        >
          <Send className="h-4 w-4" />
          Send
        </button>
      </form>
    </div>
  );
}
