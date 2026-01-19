from datetime import datetime
from typing import List, Optional
from tortoise.expressions import Q, F

from models import users

async def create_promocode(
        code: str,
        discount: float,
        description: Optional[str] = None,
        max_usage: int = 1,
        valid_from: Optional[datetime] = None,
        valid_to: Optional[datetime] = None,
        active_status: bool = True,
) -> users.PromoCode:

    return await users.PromoCode.create(
        code=code,
        discount=discount,
        description=description,
        max_usage=max_usage,
        valid_from=valid_from,
        valid_to=valid_to,
        active_status=active_status,
    )


async def get_promocode(code: str) -> Optional[users.PromoCode]:
    return await users.PromoCode.filter(code=code).first()

async def get_promocode_by_id(promocode_id: int) -> Optional[users.PromoCode]:
    return await users.PromoCode.get_or_none(id=promocode_id)

async def get_valid_promocode(code: str) -> Optional[users.PromoCode]:
    now = datetime.now()
    if len(code) >= 100:
        return None

    return await users.PromoCode.filter(
        code=code,
        active_status=True,
        used__lt=F("max_usage"),
        valid_from__lte=now,
    ).filter(
        Q(valid_to__gte=now) | Q(valid_to__isnull=True)
    ).first()

async def list_promocodes(
        active_only: bool = True,
        limit: int = 100,
        offset: int = 0,
) -> List[users.PromoCode]:
    query = users.PromoCode.all()

    if active_only:
        query = query.filter(active_status=True)

    return await query.order_by("-id").offset(offset).limit(limit)


async def update_promocode(
        code: str,
        *,
        discount: Optional[float] = None,
        description: Optional[str] = None,
        max_usage: Optional[int] = None,
        valid_from: Optional[datetime] = None,
        valid_to: Optional[datetime] = None,
        active_status: Optional[bool] = None,
) -> Optional[users.PromoCode]:
    promocode = await get_promocode(code)
    if not promocode:
        return None

    update_data = {}
    if discount is not None:
        update_data["discount"] = discount
    if description is not None:
        update_data["description"] = description
    if max_usage is not None:
        update_data["max_usage"] = max_usage
    if valid_from is not None:
        update_data["valid_from"] = valid_from
    if valid_to is not None:
        update_data["valid_to"] = valid_to
    if active_status is not None:
        update_data["active_status"] = active_status

    if update_data:
        await promocode.update_from_dict(update_data)
        await promocode.save()

    return promocode


async def delete_promocode(code: str) -> int:
    result = await users.PromoCode.filter(code=code).delete()
    return result


async def increment_promocode_usage(code: str) -> Optional[users.PromoCode]:
    promocode = await get_promocode(code)
    if promocode:
        promocode.used += 1
        await promocode.save()
    return promocode

async def deincrement_promocode_usage(code: str) -> Optional[users.PromoCode]:
    promocode = await get_promocode(code)
    if promocode:
        promocode.used -= 1
        await promocode.save()
    return promocode