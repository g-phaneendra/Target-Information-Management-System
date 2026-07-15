import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { api } from "../../lib/api";
import { useAuth } from "../../lib/auth";

type AchievementRow = {
  id: string;
  entity: { id: string; name: string };
  month: number;
  year: number;
  status: "SUBMITTED" | "VERIFIED" | "REJECTED";
  ack_number: string;
  ack_pdf: string | null;
  submitted_at: string;
  submitted_by: { name: string; email: string };
};

const STATUS_STYLE: Record<string, string> = {
  SUBMITTED: "bg-gray-100 text-gray-700",
  VERIFIED: "bg-green-100 text-green-700",
  REJECTED: "bg-red-100 text-red-700",
};

export function AchievementList() {
  const { user } = useAuth();
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["achievements"],
    queryFn: () => api.get("/achievements/").then((r) => r.data.results ?? r.data as AchievementRow[]),
    refetchInterval: 5000, // picks up the ack PDF once the background worker finishes it
  });

  const verifyMutation = useMutation({
    mutationFn: ({ id, action }: { id: string; action: "VERIFIED" | "REJECTED" }) =>
      api.post(`/achievements/${id}/verify/`, { action }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["achievements"] }),
  });

  if (isLoading) return <p className="p-6 text-sm text-ink/60">Loading...</p>;

  const rows: AchievementRow[] = data || [];

  return (
    <div className="max-w-5xl mx-auto p-6">
      <h1 className="text-xl font-semibold mb-4">All Achievement Submissions</h1>
      <div className="overflow-x-auto border rounded bg-white/60">
        <table className="w-full text-sm">
          <thead>
            <tr className="text-left border-b bg-black/5">
              <th className="p-2">Entity</th>
              <th className="p-2">Month / Year</th>
              <th className="p-2">Submitted by</th>
              <th className="p-2">Status</th>
              <th className="p-2">Acknowledgement</th>
              {user?.role === "ADMIN" && <th className="p-2">Actions</th>}
            </tr>
          </thead>
          <tbody>
            {rows.map((row) => (
              <tr key={row.id} className="border-b last:border-0">
                <td className="p-2">{row.entity.name}</td>
                <td className="p-2">{row.month}/{row.year}</td>
                <td className="p-2">{row.submitted_by.name}</td>
                <td className="p-2">
                  <span className={`px-2 py-0.5 rounded text-xs ${STATUS_STYLE[row.status]}`}>
                    {row.status}
                  </span>
                </td>
                <td className="p-2">
                  {row.ack_pdf ? (
                    <a href={row.ack_pdf} target="_blank" rel="noreferrer" className="text-accent underline">
                      {row.ack_number}
                    </a>
                  ) : (
                    <span className="text-ink/40 text-xs">generating...</span>
                  )}
                </td>
                {user?.role === "ADMIN" && (
                  <td className="p-2 space-x-2">
                    {row.status === "SUBMITTED" && (
                      <>
                        <button
                          onClick={() => verifyMutation.mutate({ id: row.id, action: "VERIFIED" })}
                          className="text-xs px-2 py-1 rounded border border-green-600 text-green-700"
                        >
                          Verify
                        </button>
                        <button
                          onClick={() => verifyMutation.mutate({ id: row.id, action: "REJECTED" })}
                          className="text-xs px-2 py-1 rounded border border-red-600 text-red-700"
                        >
                          Reject
                        </button>
                      </>
                    )}
                  </td>
                )}
              </tr>
            ))}
            {rows.length === 0 && (
              <tr>
                <td colSpan={6} className="p-4 text-center text-ink/50">No submissions yet.</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
