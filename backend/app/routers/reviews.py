from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.deps import get_current_user
from app.models.review import Review, ReviewHelpfulVote
from app.models.temple import Temple
from app.models.user import User
from app.schemas.review import ReviewFeedItem, ReviewFeedResponse, HelpfulResponse

router = APIRouter()


@router.get("/feed", response_model=ReviewFeedResponse)
async def get_feed(
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(20, le=100),
    offset: int = Query(0),
):
    count_stmt = select(func.count()).select_from(select(Review).subquery())
    total = (await db.execute(count_stmt)).scalar_one()

    stmt = (
        select(Review, User, Temple)
        .join(User, Review.user_id == User.id)
        .join(Temple, Review.temple_id == Temple.id)
        .order_by(Review.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    rows = (await db.execute(stmt)).all()

    reviews = []
    for review, user, temple in rows:
        r = ReviewFeedItem.model_validate({
            **{col.name: getattr(review, col.name) for col in Review.__table__.columns},
            "user_name": user.display_name,
            "user_avatar": user.avatar_url,
            "helpful": review.helpful_count,
            "temple_name": temple.name,
        })
        reviews.append(r)

    return ReviewFeedResponse(total=total, reviews=reviews)


@router.post("/{review_id}/helpful", response_model=HelpfulResponse)
async def vote_helpful(
    review_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    result = await db.execute(select(Review).where(Review.id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")

    existing = await db.execute(
        select(ReviewHelpfulVote).where(
            ReviewHelpfulVote.review_id == review.id,
            ReviewHelpfulVote.user_id == current_user.id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Already voted")

    vote = ReviewHelpfulVote(review_id=review.id, user_id=current_user.id)
    db.add(vote)
    review.helpful_count += 1
    await db.commit()

    return HelpfulResponse(helpful_count=review.helpful_count)


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_review(
    review_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    result = await db.execute(select(Review).where(Review.id == review_id))
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    if str(review.user_id) != str(current_user.id):
        raise HTTPException(status_code=403, detail="Not your review")

    await db.delete(review)
    await db.commit()
