# ui_components.py — стиль спортивного сайта

import flet as ft

# Палитра: тёмный фон, красный/оранжевый акцент, белый текст
CARD_BG = "#252A33"
ACCENT = "#E63946"       # красный акцент
ACCENT_HOVER = "#C1121F"
TEXT = "#F8F9FA"
SUBTEXT = "#ADB5BD"

def sports_button(label: str, on_click, text_size=16, icon=None, accent=None, text_color=None):
    accent = accent or ACCENT
    text_color = text_color or TEXT
    content = ft.Row(
        [ft.Text(label, size=text_size, weight=ft.FontWeight.W_600, color=text_color)],
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=8,
    )
    if icon:
        content.controls.insert(0, ft.Text(icon, size=text_size))
    return ft.ElevatedButton(
        content=content,
        on_click=on_click,
        style=ft.ButtonStyle(
            padding=ft.padding.symmetric(horizontal=24, vertical=14),
            shape=ft.RoundedRectangleBorder(radius=8),
            bgcolor=accent,
            color=text_color,
            overlay_color=ft.Colors.with_opacity(0.1, text_color),
            elevation=2,
        ),
    )

def d6_button(label: str, on_click, text_size=None, accent=None):
    return sports_button(label, on_click, text_size=text_size or 15, accent=accent)

def card_section(title: str, content_controls: list, padding=16, accent=None, card_bg=None):
    accent = accent or ACCENT
    card_bg = card_bg or CARD_BG
    return ft.Container(
        content=ft.Column(
            [
                ft.Text(title, size=14, weight=ft.FontWeight.BOLD, color=accent),
                ft.Divider(height=1, color=ft.Colors.with_opacity(0.2, accent)),
                *content_controls,
            ],
            spacing=12,
            expand=False,
        ),
        bgcolor=card_bg,
        border_radius=10,
        padding=padding,
        border=ft.border.all(1, ft.Colors.with_opacity(0.15, "#fff")),
    )

def styled_input(label: str, value="", width=None, accent=None, text_color=None):
    accent = accent or ACCENT
    text_color = text_color or TEXT
    return ft.TextField(
        label=label,
        value=str(value),
        width=width,
        border_color=accent,
        bgcolor="#1a1f26",
        color=text_color,
        cursor_color=accent,
    )
