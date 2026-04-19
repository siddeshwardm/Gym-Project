from fastapi import APIRouter, Depends
from app.core.database import get_database
from app.schemas.challenge_schema import LeaderboardResponse


router = APIRouter(prefix="/api/challenges", tags=["Challenges"])


@router.get("/leaderboard", response_model=LeaderboardResponse)
async def get_leaderboard(db=Depends(get_database)):
    challenge = await db.challenges.find_one()

    if not challenge:
        return {"leaderboard": {}}

    return {
        "leaderboard": challenge.get("leaderboard", {})
    }