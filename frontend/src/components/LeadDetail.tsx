import type { ContractorDetail } from '../types';
import TierBadge from './TierBadge';
import PriorityBadge from './PriorityBadge';

interface Props {
  detail: ContractorDetail;
  onToggleContacted: () => void;
}

function parseJson(raw: string | null): string[] {
  if (!raw) return [];
  try {
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

const CALL_TIME: Record<string, string> = {
  morning: '🌅 Morning (call before noon)',
  afternoon: '☀️ Afternoon (call after noon)',
  any: '🕐 Anytime',
};

export default function LeadDetail({ detail: d, onToggleContacted }: Props) {
  const talkingPoints = parseJson(d.talking_points);
  const products = parseJson(d.recommended_products);

  return (
    <div className="h-full overflow-y-auto bg-gray-50">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 px-6 py-5">
        <div className="flex items-start gap-4">
          <PriorityBadge score={d.priority_score} />
          <div className="flex-1 min-w-0">
            <h2 className="text-xl font-bold text-gray-900 leading-tight">{d.name}</h2>
            <div className="flex items-center gap-2 mt-1 flex-wrap">
              <TierBadge tier={d.certification_tier} />
              {d.rating && (
                <span className="text-sm text-gray-600">
                  ★ {d.rating.toFixed(1)} <span className="text-gray-400">({d.review_count} reviews)</span>
                </span>
              )}
            </div>
            <p className="text-sm text-gray-500 mt-1">
              {[d.city, d.state].filter(Boolean).join(', ')}
              {d.distance_miles ? ` · ${d.distance_miles.toFixed(1)} mi away` : ''}
              {d.years_in_business ? ` · ${d.years_in_business} yrs in business` : ''}
            </p>
          </div>
        </div>

        {/* Contact row */}
        <div className="flex flex-wrap gap-4 mt-4 text-sm">
          {d.phone && (
            <a
              href={`tel:${d.phone}`}
              className="flex items-center gap-1.5 text-indigo-600 hover:text-indigo-800 font-medium"
            >
              <span>📞</span> {d.phone}
            </a>
          )}
          {d.company_website && (
            <a
              href={d.company_website}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1.5 text-indigo-600 hover:text-indigo-800 font-medium"
            >
              <span>🌐</span> Website
            </a>
          )}
          {d.owner_name && (
            <span className="text-gray-600">
              <span className="text-gray-400">Owner:</span> {d.owner_name}
            </span>
          )}
          {d.bbb_rating && (
            <span className="text-gray-600">
              <span className="text-gray-400">BBB:</span> {d.bbb_rating}
              {d.bbb_accredited && ' ✓'}
            </span>
          )}
          {d.employees_estimate && (
            <span className="text-gray-600">
              <span className="text-gray-400">Size:</span> {d.employees_estimate.split(' ').slice(0, 4).join(' ')}
            </span>
          )}
        </div>
      </div>

      <div className="px-6 py-4 space-y-4">
        {/* Sales Brief */}
        <div>
          <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-2">Sales Brief</p>
          {d.sales_brief ? (
            <div className="bg-indigo-50 border-l-4 border-indigo-400 rounded-r-lg p-4">
              <p className="text-sm text-gray-800 leading-relaxed">{d.sales_brief}</p>
            </div>
          ) : (
            <div className="bg-gray-100 border-l-4 border-gray-300 rounded-r-lg p-4">
              <p className="text-sm text-gray-400 italic">
                Brief pending — run <code className="bg-gray-200 px-1 rounded text-xs">python backend/openai_synthesis.py</code>
              </p>
            </div>
          )}
        </div>

        {/* Talking Points */}
        {talkingPoints.length > 0 && (
          <div className="bg-white rounded-xl shadow-sm p-4">
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">Talking Points</p>
            <ul className="space-y-2">
              {talkingPoints.map((tp, i) => (
                <li key={i} className="flex gap-2 text-sm text-gray-700">
                  <span className="text-indigo-400 font-bold mt-0.5 flex-shrink-0">›</span>
                  <span>{tp}</span>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Recommended Products */}
        {products.length > 0 && (
          <div className="bg-white rounded-xl shadow-sm p-4">
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-3">Recommended GAF Products</p>
            <div className="flex flex-wrap gap-2">
              {products.map((p, i) => (
                <span key={i} className="text-xs bg-slate-100 text-slate-700 px-3 py-1.5 rounded-full border border-slate-200 font-medium">
                  {p}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Intel row */}
        <div className="bg-white rounded-xl shadow-sm p-4 space-y-3">
          <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider">Intel</p>
          {d.best_time_to_call && (
            <div className="flex items-center gap-2 text-sm text-gray-700">
              <span className="text-gray-400 text-xs">Best time to call:</span>
              <span className="font-medium">{CALL_TIME[d.best_time_to_call] ?? d.best_time_to_call}</span>
            </div>
          )}
          {d.priority_reasoning && (
            <div>
              <p className="text-xs text-gray-400 mb-1">Why this score</p>
              <p className="text-sm text-gray-600 leading-relaxed">{d.priority_reasoning}</p>
            </div>
          )}
          {d.gaf_profile_url && (
            <a
              href={d.gaf_profile_url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-xs text-indigo-500 hover:underline"
            >
              View GAF Profile →
            </a>
          )}
        </div>

        {/* Contacted button */}
        <button
          onClick={onToggleContacted}
          className={`w-full py-3 rounded-xl font-semibold text-sm transition-colors ${
            d.contacted
              ? 'bg-emerald-100 text-emerald-700 border border-emerald-300 hover:bg-emerald-200'
              : 'bg-indigo-600 text-white hover:bg-indigo-700'
          }`}
        >
          {d.contacted ? '✓ Contacted — click to undo' : 'Mark as Contacted'}
        </button>

        <div className="h-4" />
      </div>
    </div>
  );
}
