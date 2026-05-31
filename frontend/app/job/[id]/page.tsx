import { notFound } from "next/navigation";
import Link from "next/link";
import ScoreBadge from "@/components/ScoreBadge";
import CoverLetter from "@/components/CoverLetter";

const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

async function getJob(id: string) {
  const res = await fetch(`${API}/jobs/${id}`, { cache: "no-store" });
  return res.ok ? res.json() : null;
}

export default async function JobDetailPage({ params }: { params: { id: string } }) {
  const job = await getJob(params.id);
  if (!job) notFound();

  return (
    <div className="max-w-2xl">
      <Link href="/" className="text-sm text-gray-500 hover:text-gray-300 mb-6 inline-block">
        ← Back to matches
      </Link>

      <div className="bg-gray-900 border border-gray-800 rounded-xl p-6 mb-6">
        <div className="flex items-start justify-between gap-4 mb-3">
          <div>
            <h1 className="text-lg font-semibold text-gray-100 mb-1">{job.title}</h1>
            <p className="text-sm text-gray-400">{job.company} · {job.location}</p>
            {job.salary && <p className="text-sm text-emerald-400 mt-1">{job.salary}</p>}
          </div>
          <ScoreBadge score={job.match_score} />
        </div>

        <p className="text-sm text-gray-300 italic mb-4">"{job.match_reason}"</p>

        <a href={job.url} target="_blank" rel="noopener noreferrer"
          className="inline-block text-sm bg-gray-800 hover:bg-gray-700 text-gray-200 px-3 py-1.5 rounded-lg">
          View original posting ↗
        </a>

        <div className="border-t border-gray-800 pt-4 mt-4">
          <p className="text-xs text-gray-500 font-medium uppercase tracking-wider mb-2">Description</p>
          <p className="text-sm text-gray-300 leading-relaxed whitespace-pre-wrap line-clamp-[20]">
            {job.description}
          </p>
        </div>
      </div>

      {job.cover_letter ? (
        <div className="bg-gray-900 border border-gray-800 rounded-xl p-6">
          <p className="text-xs text-gray-500 font-medium uppercase tracking-wider mb-4">Cover Letter</p>
          <CoverLetter initial={job.cover_letter} />
        </div>
      ) : (
        <p className="text-gray-500 text-sm">No cover letter generated (score too low).</p>
      )}
    </div>
  );
}
