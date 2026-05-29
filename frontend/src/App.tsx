import { useState, useEffect, useCallback } from 'react';
import type { ContractorListItem, ContractorDetail, SortKey, TierFilter } from './types';
import { fetchContractors, fetchContractorDetail, toggleContacted } from './api';
import FilterBar from './components/FilterBar';
import LeadList from './components/LeadList';
import LeadDetail from './components/LeadDetail';

export default function App() {
  const [contractors, setContractors] = useState<ContractorListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [detail, setDetail] = useState<ContractorDetail | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);

  const [sortBy, setSortBy] = useState<SortKey>('priority_score');
  const [tierFilter, setTierFilter] = useState<TierFilter>('all');
  const [search, setSearch] = useState('');
  const [contactedFilter, setContactedFilter] = useState<boolean | undefined>(undefined);

  const loadContractors = useCallback(async () => {
    setLoading(true);
    try {
      const data = await fetchContractors({
        sort_by: sortBy,
        tier: tierFilter,
        contacted: contactedFilter,
        search: search || undefined,
      });
      setContractors(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  }, [sortBy, tierFilter, contactedFilter, search]);

  useEffect(() => {
    loadContractors();
  }, [loadContractors]);

  useEffect(() => {
    if (selectedId === null) { setDetail(null); return; }
    setDetailLoading(true);
    fetchContractorDetail(selectedId)
      .then(setDetail)
      .catch(console.error)
      .finally(() => setDetailLoading(false));
  }, [selectedId]);

  const handleToggleContacted = useCallback(async () => {
    if (!detail) return;
    try {
      const { contacted } = await toggleContacted(detail.id);
      setDetail((d) => d ? { ...d, contacted } : d);
      setContractors((cs) =>
        cs.map((c) => c.id === detail.id ? { ...c, contacted } : c)
      );
    } catch (e) {
      console.error(e);
    }
  }, [detail]);

  return (
    <div className="flex h-screen bg-gray-50 overflow-hidden">
      {/* Left panel */}
      <div className="w-96 flex-shrink-0 flex flex-col border-r border-gray-200 bg-white shadow-sm">
        <FilterBar
          search={search}
          sortBy={sortBy}
          tierFilter={tierFilter}
          contactedFilter={contactedFilter}
          totalCount={contractors.length}
          onSearch={setSearch}
          onSort={setSortBy}
          onTier={setTierFilter}
          onContacted={setContactedFilter}
        />
        <LeadList
          contractors={contractors}
          selectedId={selectedId}
          onSelect={setSelectedId}
          loading={loading}
        />
      </div>

      {/* Right panel */}
      <div className="flex-1 overflow-hidden">
        {detailLoading ? (
          <div className="h-full flex items-center justify-center text-gray-400 text-sm">
            Loading…
          </div>
        ) : detail ? (
          <LeadDetail detail={detail} onToggleContacted={handleToggleContacted} />
        ) : (
          <div className="h-full flex flex-col items-center justify-center text-center px-8">
            <div className="text-4xl mb-4">📋</div>
            <p className="text-lg font-semibold text-gray-700">Select a lead to see the full brief</p>
            <p className="text-sm text-gray-400 mt-2">
              {contractors.length > 0
                ? `${contractors.length} leads ranked by priority score`
                : 'No leads loaded yet'}
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
