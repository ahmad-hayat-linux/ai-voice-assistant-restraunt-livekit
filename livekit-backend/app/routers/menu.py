from fastapi import APIRouter

from app.menu_service import menu

router = APIRouter(tags=["menu"])


@router.get("/menu")
def get_menu():
    return menu.data
