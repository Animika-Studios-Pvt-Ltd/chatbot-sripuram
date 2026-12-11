import type { TableData } from "../../types/chat";

export function DataTable({ table }: { table: TableData }) {
  if (!table.rows.length) return null;
  return (
    <div className="my-3 overflow-x-auto rounded-xl border border-[#E5DDD0] bg-white shadow-xs">
      <table className="min-w-full divide-y divide-[#E5DDD0] text-left text-xs">
        <thead className="bg-[#F7F3EC] text-[#7A1C24]">
          <tr>
            {table.columns.map((col) => (
              <th key={col} className="px-3 py-2 font-semibold">
                {col}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-[#EFE9DF] bg-white text-slate-800">
          {table.rows.map((row, i) => (
            <tr key={i} className="hover:bg-[#FBF8F3]">
              {table.columns.map((col) => (
                <td key={col} className="whitespace-nowrap px-3 py-2">
                  {String(row[col] ?? "-")}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
