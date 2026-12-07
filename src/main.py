import flet as ft
import constants as c
from database import Database
from ui import FeelingsAppUI


def main(page: ft.Page):
    page.title = "Чувства"
    page.bgcolor = c.BG_COLOR
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    
    # Настройка системной панели статуса на Android/iOS
    page.theme = ft.Theme(
        color_scheme_seed=c.PRIMARY_COLOR,
        use_material3=True,
    )

    db = Database()
    FeelingsAppUI(page, db)


if __name__ == "__main__":
    ft.run(main)
