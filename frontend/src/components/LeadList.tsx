import type { ContractorListItem } from '../types';
import LeadCard from './LeadCard';

interface Props {
  contractors: ContractorListItem[];
  selectedId: number | null;
  onSelect: (id: number) => void;
  loading: boolean;
}

export default function LeadList({ contractors, selectedId, onSelect, loading }: Props) {
  if (loading) {
    return (
      <div className="flex-1 flex items-center justify-center text-gray-400 text-sm">
        Loading leads…
      </div>
    );
  }

  if (contractors.length === 0) {
    return (
      <div className="flex-1 flex items-center justify-center text-gray-400 text-sm px-4 text-center">
        No contractors match your filters.
      </div>
    );
  }

  return (
    <div className="flex-1 overflow-y-auto divide-y divide-gray-100">
      {contractors.map((c) => (
        <LeadCard
          key={c.id}
          contractor={c}
          selected={c.id === selectedId}
          onClick={() => onSelect(c.id)}
        />
      ))}
    </div>
  );
}
