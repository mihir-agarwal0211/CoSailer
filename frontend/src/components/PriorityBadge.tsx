export default function PriorityBadge({ score, size = 'md' }: { score: number | null; size?: 'sm' | 'md' }) {
  const sizeClass = size === 'sm' ? 'w-9 h-9 text-xs' : 'w-11 h-11 text-sm';

  if (score === null || score === undefined) {
    return (
      <div className={`${sizeClass} rounded-full bg-gray-200 flex items-center justify-center text-gray-400 font-bold flex-shrink-0`}>
        —
      </div>
    );
  }

  const colorClass =
    score >= 8 ? 'bg-rose-500 text-white' :
    score >= 6 ? 'bg-amber-400 text-white' :
    'bg-blue-400 text-white';

  return (
    <div className={`${sizeClass} rounded-full ${colorClass} flex items-center justify-center font-bold flex-shrink-0`}>
      {score.toFixed(1)}
    </div>
  );
}
