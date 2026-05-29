const TIERS: Record<string, { label: string; className: string }> = {
  presidents_club: {
    label: "President's Club",
    className: 'bg-amber-100 text-amber-800 border border-amber-300',
  },
  master_elite: {
    label: 'Master Elite',
    className: 'bg-blue-100 text-blue-800 border border-blue-300',
  },
  certified_plus: {
    label: 'Certified Plus',
    className: 'bg-green-100 text-green-700 border border-green-300',
  },
  certified: {
    label: 'Certified',
    className: 'bg-gray-100 text-gray-600 border border-gray-300',
  },
};

export default function TierBadge({ tier }: { tier: string | null }) {
  if (!tier) return null;
  const config = TIERS[tier] ?? { label: tier, className: 'bg-gray-100 text-gray-600 border border-gray-300' };
  return (
    <span className={`text-xs font-medium px-2 py-0.5 rounded-full whitespace-nowrap ${config.className}`}>
      {config.label}
    </span>
  );
}
