from pydantic import BaseModel
from typing import Dict


class LeaderboardResponse(BaseModel):
    leaderboard: Dict[str, int]