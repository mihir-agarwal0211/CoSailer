export interface ContractorListItem {
  id: number;
  name: string | null;
  city: string | null;
  state: string | null;
  certification_tier: string | null;
  rating: number | null;
  review_count: number | null;
  distance_miles: number | null;
  priority_score: number | null;
  contacted: boolean | null;
  sales_brief: string | null;
  best_time_to_call: string | null;
}

export interface ContractorDetail extends ContractorListItem {
  phone: string | null;
  address: string | null;
  zip: string | null;
  specialties: string | null;
  gaf_profile_url: string | null;
  company_website: string | null;
  years_in_business: number | null;
  owner_name: string | null;
  founded_year: number | null;
  company_description: string | null;
  employees_estimate: string | null;
  revenue_estimate: string | null;
  bbb_rating: string | null;
  bbb_accredited: boolean | null;
  recent_news: string | null;
  certifications: string | null;
  service_areas: string | null;
  talking_points: string | null;
  recommended_products: string | null;
  priority_reasoning: string | null;
}

export type SortKey = 'priority_score' | 'rating' | 'review_count' | 'distance_miles';
export type TierFilter = 'all' | 'presidents_club' | 'master_elite' | 'certified_plus' | 'certified';
