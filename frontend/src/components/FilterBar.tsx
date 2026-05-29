import { useEffect, useRef } from 'react';
import type { SortKey, TierFilter } from '../types';

interface Props {
  search: string;
  sortBy: SortKey;
  tierFilter: TierFilter;
  contactedFilter: boolean | undefined;
  totalCount: number;
  onSearch: (v: string) => void;
  onSort: (v: SortKey) => void;
  onTier: (v: TierFilter) => void;
  onContacted: (v: boolean | undefined) => void;
}

const TIERS: { value: TierFilter; label: string }[] = [
  { value: 'all', label: 'All' },
  { value: 'presidents_club', label: "Pres. Club" },
  { value: 'master_elite', label: 'Master Elite' },
];

export default function FilterBar({
  search, sortBy, tierFilter, contactedFilter,
  totalCount, onSearch, onSort, onTier, onContacted,
}: Props) {
  const debounceRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  function handleSearch(v: string) {
    if (debounceRef.current) clearTimeout(debounceRef.current);
    debounceRef.current = setTimeout(() => onSearch(v), 300);
  }

  useEffect(() => () => { if (debounceRef.current) clearTimeout(debounceRef.current); }, []);

  return (
    <div className="p-3 bg-white border-b border-gray-200 space-y-2">
      <div className="flex items-center justify-between">
        <h1 className="text-base font-bold text-gray-900">CoSailor</h1>
        <span className="text-xs text-gray-400">{totalCount} leads</span>
      </div>

      <input
        type="text"
        placeholder="Search company name…"
        defaultValue={search}
        onChange={(e) => handleSearch(e.target.value)}
        className="w-full text-sm border border-gray-200 rounded-lg px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-indigo-300 placeholder-gray-400"
      />

      <div className="flex items-center gap-2">
        <select
          value={sortBy}
          onChange={(e) => onSort(e.target.value as SortKey)}
          className="text-xs border border-gray-200 rounded-md px-2 py-1 focus:outline-none focus:ring-1 focus:ring-indigo-300 text-gray-700"
        >
          <option value="priority_score">Priority Score</option>
          <option value="rating">Rating</option>
          <option value="review_count">Reviews</option>
          <option value="distance_miles">Distance</option>
        </select>

        <div className="flex gap-1">
          {TIERS.map((t) => (
            <button
              key={t.value}
              onClick={() => onTier(t.value)}
              className={`text-xs px-2 py-1 rounded-md border transition-colors ${
                tierFilter === t.value
                  ? 'bg-indigo-500 text-white border-indigo-500'
                  : 'bg-white text-gray-600 border-gray-200 hover:border-indigo-300'
              }`}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      <div className="flex gap-1">
        {([
          [undefined, 'All'],
          [false, 'Uncontacted'],
          [true, 'Contacted'],
        ] as [boolean | undefined, string][]).map(([val, label]) => (
          <button
            key={String(val)}
            onClick={() => onContacted(val)}
            className={`text-xs px-2 py-1 rounded-md border transition-colors ${
              contactedFilter === val
                ? 'bg-gray-700 text-white border-gray-700'
                : 'bg-white text-gray-600 border-gray-200 hover:border-gray-400'
            }`}
          >
            {label}
          </button>
        ))}
      </div>
    </div>
  );
}
