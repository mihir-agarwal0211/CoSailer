import type { ContractorListItem, ContractorDetail } from './types';

const BASE = '/api';

export async function fetchContractors(params: {
  sort_by?: string;
  tier?: string;
  contacted?: boolean;
  search?: string;
}): Promise<ContractorListItem[]> {
  const url = new URL(BASE + '/contractors', window.location.origin);
  if (params.sort_by) url.searchParams.set('sort_by', params.sort_by);
  if (params.tier && params.tier !== 'all') url.searchParams.set('tier', params.tier);
  if (params.contacted !== undefined) url.searchParams.set('contacted', String(params.contacted));
  if (params.search) url.searchParams.set('search', params.search);
  const res = await fetch(url.toString());
  if (!res.ok) throw new Error('Failed to fetch contractors');
  return res.json();
}

export async function fetchContractorDetail(id: number): Promise<ContractorDetail> {
  const res = await fetch(`${BASE}/contractors/${id}`);
  if (!res.ok) throw new Error('Not found');
  return res.json();
}

export async function toggleContacted(id: number): Promise<{ id: number; contacted: boolean }> {
  const res = await fetch(`${BASE}/contractors/${id}/contacted`, { method: 'PATCH' });
  if (!res.ok) throw new Error('Toggle failed');
  return res.json();
}
