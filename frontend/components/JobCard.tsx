import Link from "next/link";
import ScoreBadge from "./ScoreBadge";

interface Job {
  id: string;
  source: string;
  title: string;
  company: string;
  location: string;
  remote: string;
  salary: string | null;
  match_score: number;
  match_reason: string;
}

export default function JobCard({ job }: { job: Job }) {
  const top = job.match_score >= 9;
  return (
    <Link href={`/job/${job.id}`}>
      <div className={`
        rounded-xl border p-4 mb-3 cursor-pointer transition-all hover:bg-gray-800/60
        ${top ? "border-emerald-500/50 bg-emerald-500/5" : "border-gray-800 bg-gray-900/50"}
      `}>
        <div className="flex items-start justify-between gap-4">
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 mb-1">
              <ScoreBadge score={job.match_score} />
              <span className="text-xs text-gray-500 uppercase tracking-wider">{job.source}</span>
              {job.salary && <span className="text-xs text-emerald-400">{job.salary}</span>}
            </div>
            <p className="font-medium text-gray-200 truncate">{job.title}</p>
            <p className="text-sm text-gray-400 truncate">{job.company} · {job.location}</p>
            <p className="text-xs text-gray-500 mt-2 italic line-clamp-2">{job.match_reason}</p>
          </div>
        </div>
      </div>
    </Link>
  );
}
