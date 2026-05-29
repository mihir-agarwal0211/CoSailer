import type { ContractorListItem } from '../types';
import TierBadge from './TierBadge';
import PriorityBadge from './PriorityBadge';

interface Props {
  contractor: ContractorListItem;
  selected: boolean;
  onClick: () => void;
}

const CALL_TIME_LABEL: Record<string, string> = {
  morning: '🌅 Morning',
  afternoon: '☀️ Afternoon',
  any: 'Anytime',
};

export default function LeadCard({ contractor: c, selected, onClick }: Props) {
  return (
    <button
      onClick={onClick}
      className={`w-full text-left px-3 py-3 flex gap-3 items-start border-l-4 transition-colors ${
        selected
          ? 'border-l-indigo-500 bg-indigo-50'
          : 'border-l-transparent hover:bg-gray-50'
      }`}
    >
      <PriorityBadge score={c.priority_score} size="sm" />

      <div className="flex-1 min-w-0">
        <div className="flex items-start justify-between gap-1">
          <p className="font-semibold text-gray-900 text-sm leading-tight truncate">{c.name}</p>
          {c.contacted && (
            <span className="text-xs text-emerald-600 font-medium flex-shrink-0">✓ Done</span>
          )}
        </div>

        <p className="text-xs text-gray-500 mt-0.5">
          {[c.city, c.state].filter(Boolean).join(', ')}
          {c.distance_miles ? ` · ${c.distance_miles.toFixed(1)} mi` : ''}
        </p>

        <div className="flex items-center gap-2 mt-1.5 flex-wrap">
          <TierBadge tier={c.certification_tier} />
          {c.rating && (
            <span className="text-xs text-gray-500">
              ★ {c.rating.toFixed(1)} <span className="text-gray-400">({c.review_count})</span>
            </span>
          )}
          {c.best_time_to_call && c.best_time_to_call !== 'any' && (
            <span className="text-xs text-gray-400">{CALL_TIME_LABEL[c.best_time_to_call] ?? c.best_time_to_call}</span>
          )}
        </div>
      </div>
    </button>
  );
}
