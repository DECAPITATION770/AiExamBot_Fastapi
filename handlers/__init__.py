from .base import router as base_router
from .buy_script import router as buy_script_router
from .for_admins import router as for_admins_router
from .my_scripts import router as my_scripts_router
from .set_language import router as set_language_router
from .refferal import router as refferal_router

__all__ = [
    "base_router",
    "buy_script_router",
    "for_admins_router",
    "my_scripts_router",
    "set_language_router",
    "refferal_router"
]

