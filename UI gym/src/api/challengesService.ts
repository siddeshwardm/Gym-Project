import apiClient from './client';

export interface Challenge {
  _id: string;
  name: string;
  description: string;
  start_date: string;
  end_date: string;
  goal: string;
  reward?: string;
  is_active: boolean;
}

export interface LeaderboardEntry {
  rank: number;
  member_id: string;
  member_name: string;
  member_avatar?: string;
  score: number;
  progress: number;
  badge?: string;
}

export interface LeaderboardResponse {
  challenge_id: string;
  challenge_name: string;
  entries: LeaderboardEntry[];
  user_rank?: number;
  user_score?: number;
}

export interface ChallengeListResponse {
  challenges: Challenge[];
  total: number;
}

export const challengesService = {
  // Get leaderboard for a challenge
  getLeaderboard: (challengeId?: string, limit = 50): Promise<LeaderboardResponse> =>
    apiClient.get('/api/challenges/leaderboard', {
      params: {
        ...(challengeId && { challenge_id: challengeId }),
        limit,
      },
    }),

  // Get all challenges
  getChallenges: (page = 1, pageSize = 20): Promise<ChallengeListResponse> =>
    apiClient.get('/api/challenges', { params: { page, page_size: pageSize } }),

  // Get challenge details
  getChallengeById: (challengeId: string): Promise<Challenge> =>
    apiClient.get(`/api/challenges/${challengeId}`),

  // Join challenge
  joinChallenge: (challengeId: string): Promise<{ message: string; joined_at: string }> =>
    apiClient.post(`/api/challenges/${challengeId}/join`, {}),

  // Leave challenge
  leaveChallenge: (challengeId: string): Promise<{ message: string }> =>
    apiClient.post(`/api/challenges/${challengeId}/leave`, {}),

  // Get user rank in challenge
  getUserRank: (challengeId: string): Promise<{ rank: number; score: number; percentile: number }> =>
    apiClient.get(`/api/challenges/${challengeId}/my-rank`),

  // Create challenge (admin only)
  createChallenge: (data: Partial<Challenge>): Promise<Challenge> =>
    apiClient.post('/api/challenges', data),

  // Update challenge (admin only)
  updateChallenge: (challengeId: string, data: Partial<Challenge>): Promise<Challenge> =>
    apiClient.put(`/api/challenges/${challengeId}`, data),

  // Delete challenge (admin only)
  deleteChallenge: (challengeId: string): Promise<{ message: string }> =>
    apiClient.delete(`/api/challenges/${challengeId}`),
};
