from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, text, or_
from sqlalchemy.orm import selectinload

from app.models.temple import Temple


async def search_temples(
    db: AsyncSession,
    q: str | None = None,
    state: str | None = None,
    deity: str | None = None,
    lat: float | None = None,
    lng: float | None = None,
    radius_km: float | None = None,
    limit: int = 20,
    offset: int = 0,
) -> tuple[int, list[Temple]]:
    stmt = select(Temple)

    filters = []

    if q:
        pattern = f"%{q}%"
        filters.append(
            or_(
                Temple.name.ilike(pattern),
                Temple.city.ilike(pattern),
                Temple.state.ilike(pattern),
                Temple.deity.ilike(pattern),
            )
        )

    if state:
        filters.append(Temple.state.ilike(f"%{state}%"))

    if deity:
        filters.append(Temple.deity.ilike(f"%{deity}%"))

    if lat is not None and lng is not None and radius_km is not None:
        point_wkt = f"SRID=4326;POINT({lng} {lat})"
        filters.append(
            func.ST_DWithin(
                Temple.coordinates,
                func.ST_GeogFromText(point_wkt),
                radius_km * 1000,
            )
        )

    if filters:
        for f in filters:
            stmt = stmt.where(f)

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total_result = await db.execute(count_stmt)
    total = total_result.scalar_one()

    stmt = stmt.order_by(Temple.rating_avg.desc(), Temple.review_count.desc())
    stmt = stmt.limit(limit).offset(offset)

    result = await db.execute(stmt)
    temples = result.scalars().all()

    return total, list(temples)


async def get_temple_by_id(db: AsyncSession, temple_id: str) -> Temple | None:
    result = await db.execute(
        select(Temple).where(Temple.id == temple_id)
    )
    return result.scalar_one_or_none()
