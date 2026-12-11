import type { KPICard } from "../../types/chat";

export function KPICards({ cards }: { cards: KPICard[] }) {
  if (!cards.length) return null;
  return (
    <div className="my-3 grid grid-cols-2 gap-3 sm:grid-cols-4">
      {cards.map((card) => (
        <div
          key={card.label}
          className="rounded-xl border border-[#E5DDD0] bg-white p-3 shadow-xs"
        >
          <p className="text-xs font-medium text-[#7A1C24]">{card.label}</p>
          <p className="mt-1 text-lg font-bold text-slate-900">{card.value}</p>
          {card.subtext && (
            <p className="mt-0.5 text-[11px] text-slate-500">{card.subtext}</p>
          )}
        </div>
      ))}
    </div>
  );
}
