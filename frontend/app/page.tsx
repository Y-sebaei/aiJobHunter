import JobCard from "@/components/JobCard";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function getJobs(minScore: number) {
  const res = await fetch(`${API}/jobs?min_score=${minScore}`, { cache: "no-store" });
  return res.ok ? res.json() : [];
}

async function getStats() {
  const res = await fetch(`${API}/stats`, { cache: "no-store" });
  return res.ok ? res.json() : null;
}

export default async function DashboardPage({
  searchParams,
}: {
  searchParams: { min?: string };
}) {
  const minScore = parseInt(searchParams.min ?? "6", 10);
  const [jobs, stats] = await Promise.all([getJobs(minScore), getStats()]);

  return (
    <div>
      {stats && (
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mb-8">
          {[
            { label: "Top matches (9+)", value: stats.top_matches, color: "text-emerald-400" },
            { label: "Good matches (6-8)", value: stats.good_matches, color: "text-blue-400" },
            { label: "RemoteOK", value: stats.by_source.remoteok, color: "text-gray-300" },
            { label: "WeWorkRemotely", value: stats.by_source.weworkremotely, color: "text-gray-300" },
          ].map((s) => (
            <div key={s.label} className="bg-gray-900 border border-gray-800 rounded-xl p-4">
              <p className="text-xs text-gray-500 mb-1">{s.label}</p>
              <p className={`text-2xl font-bold ${s.color}`}>{s.value}</p>
            </div>
          ))}
        </div>
      )}

      <div className="flex gap-2 mb-6 flex-wrap">
        {[
          { label: "All matches (6+)", min: 6 },
          { label: "Good (7+)", min: 7 },
          { label: "Top (8+)", min: 8 },
          { label: "Perfect (9+)", min: 9 },
        ].map((f) => (
          <a key={f.min} href={`/?min=${f.min}`}
            className={`text-sm px-3 py-1.5 rounded-lg border transition-colors
              ${minScore === f.min
                ? "bg-emerald-600 border-emerald-600 text-white"
                : "border-gray-700 text-gray-400 hover:border-gray-500"}`}>
            {f.label}
          </a>
        ))}
      </div>

      {jobs.length === 0 ? (
        <p className="text-gray-500 text-sm text-center py-12">
          No jobs yet. Trigger /refresh-jobs from n8n or the API to get started.
        </p>
      ) : (
        jobs.map((j: any) => <JobCard key={j.id} job={j} />)
      )}
    </div>
  );
}
