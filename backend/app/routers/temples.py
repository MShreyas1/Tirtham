from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.deps import get_current_user
from app.models.temple import Temple
from app.models.review import Review
from app.models.user import User
from app.schemas.temple import TempleListItem, TempleDetail, TempleListResponse
from app.schemas.review import ReviewCreate, ReviewOut, ReviewListResponse
from app.services.temples import search_temples, get_temple_by_id

router = APIRouter()


def _build_temple_schema(temple: Temple, schema_cls):
    """Convert ORM Temple to a schema, extracting lat/lng from PostGIS geometry."""
    data = {col.name: getattr(temple, col.name) for col in Temple.__table__.columns}

    # Schema uses "rating" (frontend field name), model stores "rating_avg"
    data["rating"] = float(data.pop("rating_avg", 0) or 0)

    # Extract coordinates from PostGIS geography column
    coords = None
    if temple.coordinates is not None:
        from geoalchemy2.shape import to_shape
        try:
            point = to_shape(temple.coordinates)
            coords = {"latitude": point.y, "longitude": point.x}
        except Exception:
            pass

    data["coordinates"] = coords
    return schema_cls.model_validate(data)


@router.get("", response_model=TempleListResponse)
async def list_temples(
    db: Annotated[AsyncSession, Depends(get_db)],
    q: str | None = Query(None),
    state: str | None = Query(None),
    deity: str | None = Query(None),
    lat: float | None = Query(None),
    lng: float | None = Query(None),
    radius_km: float | None = Query(None),
    limit: int = Query(20, le=100),
    offset: int = Query(0),
):
    total, temples = await search_temples(
        db, q=q, state=state, deity=deity,
        lat=lat, lng=lng, radius_km=radius_km,
        limit=limit, offset=offset,
    )
    items = [_build_temple_schema(t, TempleListItem) for t in temples]
    return TempleListResponse(total=total, temples=items)


@router.get("/{temple_id}", response_model=TempleDetail)
async def get_temple(temple_id: str, db: Annotated[AsyncSession, Depends(get_db)]):
    temple = await get_temple_by_id(db, temple_id)
    if not temple:
        raise HTTPException(status_code=404, detail="Temple not found")
    return _build_temple_schema(temple, TempleDetail)


@router.get("/{temple_id}/reviews", response_model=ReviewListResponse)
async def get_temple_reviews(
    temple_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    limit: int = Query(20, le=100),
    offset: int = Query(0),
    sort: str = Query("recent"),
):
    temple = await get_temple_by_id(db, temple_id)
    if not temple:
        raise HTTPException(status_code=404, detail="Temple not found")

    stmt = (
        select(Review, User)
        .join(User, Review.user_id == User.id)
        .where(Review.temple_id == temple.id)
    )

    if sort == "helpful":
        stmt = stmt.order_by(Review.helpful_count.desc())
    else:
        stmt = stmt.order_by(Review.created_at.desc())

    count_stmt = select(func.count()).select_from(
        select(Review).where(Review.temple_id == temple.id).subquery()
    )
    total = (await db.execute(count_stmt)).scalar_one()

    stmt = stmt.limit(limit).offset(offset)
    rows = (await db.execute(stmt)).all()

    reviews = []
    for review, user in rows:
        r = ReviewOut.model_validate({
            **{col.name: getattr(review, col.name) for col in Review.__table__.columns},
            "user_name": user.display_name,
            "user_avatar": user.avatar_url,
            "helpful": review.helpful_count,
        })
        reviews.append(r)

    return ReviewListResponse(total=total, reviews=reviews)


@router.post("/{temple_id}/reviews", response_model=ReviewOut, status_code=status.HTTP_201_CREATED)
async def create_review(
    temple_id: str,
    body: ReviewCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
):
    temple = await get_temple_by_id(db, temple_id)
    if not temple:
        raise HTTPException(status_code=404, detail="Temple not found")

    # Check one review per user per temple
    existing = await db.execute(
        select(Review).where(
            Review.temple_id == temple.id,
            Review.user_id == current_user.id,
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="You have already reviewed this temple")

    review = Review(
        temple_id=temple.id,
        user_id=current_user.id,
        **body.model_dump(exclude_none=False),
    )
    db.add(review)
    await db.commit()
    await db.refresh(review)

    # Update temple stats manually (triggers handle this in prod; here for dev)
    result = await db.execute(
        select(func.avg(Review.rating), func.count(Review.id))
        .where(Review.temple_id == temple.id)
    )
    avg_rating, count = result.one()
    temple.rating_avg = float(avg_rating or 0)
    temple.review_count = count
    await db.commit()

    return ReviewOut.model_validate({
        **{col.name: getattr(review, col.name) for col in Review.__table__.columns},
        "user_name": current_user.display_name,
        "user_avatar": current_user.avatar_url,
        "helpful": review.helpful_count,
    })
