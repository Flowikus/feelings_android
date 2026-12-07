import flet as ft
import constants as c
from database import Database


class FeelingsAppUI:
    def __init__(self, page: ft.Page, db: Database):
        self.page = page
        self.db = db
        self.selected_ids: set[int] = set()

        # Основной контейнер с отступами
        self.content_area = ft.Container(
            expand=True,
            padding=ft.Padding.symmetric(horizontal=c.PADDING_MAIN, vertical=12),
        )

        # Нижняя панель навигации
        self.page.navigation_bar = ft.NavigationBar(
            bgcolor=c.CARD_COLOR,
            indicator_color=c.CHIP_BG_COLOR,
            selected_index=0,
            height=65,
            on_change=self._on_tab_change,
            destinations=[
                ft.NavigationBarDestination(
                    icon=ft.Icons.EDIT_NOTE_OUTLINED,
                    selected_icon=ft.Icons.EDIT_NOTE,
                    label="Запись",
                ),
                ft.NavigationBarDestination(
                    icon=ft.Icons.HISTORY_OUTLINED,
                    selected_icon=ft.Icons.HISTORY,
                    label="История",
                ),
            ],
        )

        # SafeArea защищает контент от камеры/челки сверху
        self.page.add(ft.SafeArea(content=self.content_area, expand=True))
        self.render_entry_tab()

    def _on_tab_change(self, e: ft.ControlEvent):
        if e.control.selected_index == 0:
            self.render_entry_tab()
        else:
            self.render_history_tab()

    def render_entry_tab(self):
        self.selected_ids.clear()

        if self.db.has_entry_today():
            self.content_area.content = ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
                controls=[
                    ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE, size=72, color=c.PRIMARY_COLOR),
                    ft.Text(
                        "Сегодняшняя запись уже зафиксирована",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=c.TEXT_COLOR,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.Text(
                        "Возвращайтесь завтра, чтобы продолжить отмечать эмоции",
                        size=c.SUBTITLE_SIZE,
                        color=c.MUTED_TEXT_COLOR,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
            )
            self.page.update()
            return

        counter_text = ft.Text(
            "Выберите одну или несколько эмоций",
            size=c.SUBTITLE_SIZE,
            color=c.MUTED_TEXT_COLOR,
        )

        # Полноширинная кнопка для удобного нажатия большим пальцем
        save_btn = ft.ElevatedButton(
            content=ft.Text("Сохранить запись", size=16, weight=ft.FontWeight.W_600),
            bgcolor=c.PRIMARY_COLOR,
            color=c.CARD_COLOR,
            disabled=True,
            height=c.BUTTON_HEIGHT,
            width=float("inf"),
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=c.BORDER_RADIUS),
            ),
            on_click=lambda _: self._open_confirm_dialog(),
        )

        def on_chip_select(e: ft.ControlEvent, emo_id: int):
            """Обрабатывает выбор/снятие чипа и обновляет UI."""
            chip: ft.Chip = e.control
            if chip.selected:
                self.selected_ids.add(emo_id)
                chip.bgcolor = c.CHIP_SELECTED_COLOR
                chip.label.color = c.CARD_COLOR
            else:
                self.selected_ids.discard(emo_id)
                chip.bgcolor = c.CHIP_BG_COLOR
                chip.label.color = c.TEXT_COLOR

            count = len(self.selected_ids)
            counter_text.value = (
                f"Выбрано эмоций: {count}" if count > 0 else "Выберите одну или несколько эмоций"
            )
            save_btn.disabled = count == 0
            self.page.update()

        # Генерируем компактные чипы вместо длинного списка чекбоксов
        chips = []
        for emo_id, emo_name in self.db.get_all_emotions():
            chip = ft.Chip(
                label=ft.Text(emo_name, color=c.TEXT_COLOR, size=14),
                bgcolor=c.CHIP_BG_COLOR,
                selected_color=c.CHIP_SELECTED_COLOR,
                show_checkmark=False,
                padding=ft.Padding.symmetric(horizontal=10, vertical=8),
                shape=ft.RoundedRectangleBorder(radius=20),
                on_select=lambda e, eid=emo_id: on_chip_select(e, eid),
            )
            chips.append(chip)

        # Прокручиваемая область с сеткой чипов
        scrollable_chips = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            controls=[
                ft.Row(
                    controls=chips,
                    wrap=True,
                    spacing=c.CHIP_SPACING,
                    run_spacing=c.CHIP_SPACING,
                )
            ],
        )

        self.content_area.content = ft.Column(
            spacing=12,
            expand=True,
            controls=[
                ft.Text(
                    "Что вы чувствуете сегодня?",
                    size=c.TITLE_SIZE,
                    weight=ft.FontWeight.BOLD,
                    color=c.TEXT_COLOR,
                ),
                counter_text,
                scrollable_chips,
                ft.Container(content=save_btn, padding=ft.Padding.only(top=4)),
            ],
        )
        self.page.update()

    def _open_confirm_dialog(self):
        def confirm_save(_):
            self.db.save_today_entry(list(self.selected_ids))
            self.page.pop_dialog()
            self.render_entry_tab()

        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Подтверждение", color=c.TEXT_COLOR, weight=ft.FontWeight.BOLD),
            content=ft.Text(
                "После сохранения запись нельзя будет изменить или удалить. Продолжить?",
                color=c.TEXT_COLOR,
                size=15,
            ),
            actions_alignment=ft.MainAxisAlignment.END,
            actions=[
                ft.TextButton(
                    "Отмена",
                    on_click=lambda _: self.page.pop_dialog(),
                ),
                ft.ElevatedButton(
                    "Сохранить",
                    bgcolor=c.PRIMARY_COLOR,
                    color=c.CARD_COLOR,
                    on_click=confirm_save,
                ),
            ],
        )
        self.page.show_dialog(dialog)

    def render_history_tab(self):
        records = self.db.get_history()
        if not records:
            self.content_area.content = ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=10,
                controls=[
                    ft.Icon(ft.Icons.INBOX_OUTLINED, size=56, color=c.MUTED_TEXT_COLOR),
                    ft.Text(
                        "Пока нет существующих записей",
                        size=16,
                        color=c.MUTED_TEXT_COLOR,
                    ),
                ],
            )
            self.page.update()
            return

        cards = []
        for entry_date, emotions_str in records:
            # Отображаем эмоции в истории в виде аккуратных тегов
            emotion_tags = [
                ft.Container(
                    content=ft.Text(emo.strip(), size=13, color=c.TEXT_COLOR),
                    bgcolor=c.CHIP_BG_COLOR,
                    padding=ft.Padding.symmetric(horizontal=10, vertical=4),
                    border_radius=12,
                )
                for emo in emotions_str.split(",")
            ]

            card = ft.Container(
                bgcolor=c.CARD_COLOR,
                padding=16,
                border_radius=c.BORDER_RADIUS,
                shadow=ft.BoxShadow(
                    spread_radius=0,
                    blur_radius=6,
                    color="#0D000000",
                    offset=ft.Offset(0, 2),
                ),
                content=ft.Column(
                    spacing=10,
                    cross_alignment=ft.CrossAxisAlignment.START,
                    controls=[
                        ft.Text(
                            entry_date,
                            size=15,
                            weight=ft.FontWeight.BOLD,
                            color=c.PRIMARY_COLOR,
                        ),
                        ft.Row(
                            controls=emotion_tags,
                            wrap=True,
                            spacing=6,
                            run_spacing=6,
                        ),
                    ],
                ),
            )
            cards.append(card)

        self.content_area.content = ft.Column(
            spacing=12,
            expand=True,
            controls=[
                ft.Text(
                    "История записей",
                    size=c.TITLE_SIZE,
                    weight=ft.FontWeight.BOLD,
                    color=c.TEXT_COLOR,
                ),
                ft.ListView(controls=cards, expand=True, spacing=12),
            ],
        )
        self.page.update()
