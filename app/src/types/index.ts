export interface Temple {
  id: string;
  name: string;
  deity: string;
  location: string;
  city: string;
  state: string;
  description: string;
  imageUrl: string;
  rating: number;
  reviewCount: number;
  tags: string[];
  coordinates?: {
    latitude: number;
    longitude: number;
  };
}

export interface Review {
  id: string;
  templeId: string;
  userId: string;
  userName: string;
  userAvatar?: string;
  rating: number;
  title: string;
  body: string;
  visitDate: string;
  crowdLevel: 'low' | 'moderate' | 'high' | 'very_high';
  cleanliness: number;
  accessibility: number;
  photos?: string[];
  helpful: number;
  createdAt: string;
}

export interface User {
  id: string;
  displayName: string;
  email: string;
  avatar?: string;
  templesVisited: number;
  reviewsWritten: number;
  joinedAt: string;
}

export type CrowdLevel = Review['crowdLevel'];

export const CROWD_LABELS: Record<CrowdLevel, string> = {
  low: 'Not Crowded',
  moderate: 'Moderate',
  high: 'Crowded',
  very_high: 'Very Crowded',
};
