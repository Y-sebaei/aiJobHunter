export default function ScoreBadge({ score }: { score: number }) {
  const color =
    score >= 9 ? "bg-emerald-500/20 text-emerald-400 border-emerald-500/40" :
    score >= 7 ? "bg-blue-500/20 text-blue-400 border-blue-500/40" :
    score >= 6 ? "bg-yellow-500/20 text-yellow-400 border-yellow-500/40" :
                 "bg-gray-500/20 text-gray-400 border-gray-500/40";

  return (
    <span className={`text-xs font-bold px-2 py-0.5 rounded-full border ${color}`}>
      {score}/10
    </span>
  );
}
