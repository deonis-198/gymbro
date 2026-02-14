import flet as ft
from database import (
    load_data, save_data, add_or_update_exercise, get_day_data,
    total_days_trained, first_training_day, get_sorted_days,
    get_exercise_templates, add_exercise_template, remove_exercise_template,
    clear_all_exercise_templates, clear_statistics_keep_profile,
    get_days_with_trainings, delete_day, reset_all_data,
    get_app_settings, set_app_settings, DEFAULT_APP_SETTINGS,
)
from utils import stronger_percent_and_phrase, get_first_workout_summary
from ui_components import styled_input, d6_button, sports_button, card_section
from datetime import datetime

# Тема (подставляется из data при загрузке и в отладке)
BG = "#0D1117"
HEADER_BG = "#161B22"
ACCENT = "#E63946"
CARD_BG = "#252A33"
TEXT = "#F8F9FA"
SUBTEXT = "#ADB5BD"

def main(page: ft.Page):
    data = load_data()
    # Применяем сохранённую тему
    def apply_theme():
        global BG, HEADER_BG, ACCENT, CARD_BG
        s = get_app_settings(data)
        BG = s.get("bg", DEFAULT_APP_SETTINGS["bg"])
        HEADER_BG = s.get("header_bg", DEFAULT_APP_SETTINGS["header_bg"])
        ACCENT = s.get("accent", DEFAULT_APP_SETTINGS["accent"])
        CARD_BG = s.get("card_bg", DEFAULT_APP_SETTINGS["card_bg"])
        page.bgcolor = BG
        page.title = "GUM BRO"
        page.padding = 20

    apply_theme()

    main_content = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=16)
    current_day_str = [datetime.now().strftime("%Y-%m-%d")]

    def snack(msg):
        page.snack_bar = ft.SnackBar(ft.Text(msg, color=TEXT), bgcolor=ACCENT)
        page.snack_bar.open = True
        page.update()

    def pick_date_then_show_day():
        date_picker.open = True
        page.update()

    def on_date_changed(e):
        if e.control.value:
            current_day_str[0] = e.control.value.strftime("%Y-%m-%d")
            date_picker.open = False
            page.update()
            show_day_page()

    date_picker = ft.DatePicker(
        value=datetime.now(),
        on_change=on_date_changed,
        first_date=datetime(2020, 1, 1),
        last_date=datetime(2030, 12, 31),
    )
    page.overlay.append(date_picker)

    def show_main():
        main_content.controls.clear()
        today = datetime.now().strftime("%d.%m.%Y")
        user = data.get("user", {})
        name = user.get("name", "") or "—"
        weight = user.get("weight", "") or "—"
        height = user.get("height", "") or "—"

        calendar_btn = ft.IconButton(icon=ft.Icons.CALENDAR_MONTH, icon_color=ACCENT, tooltip="Выбрать дату", on_click=lambda e: pick_date_then_show_day())
        date_btn = ft.TextButton(content=ft.Text(today, color=TEXT, size=16, weight=ft.FontWeight.W_500), tooltip="Выбрать день", on_click=lambda e: pick_date_then_show_day())
        calendar_row = ft.Row([calendar_btn, date_btn], alignment=ft.MainAxisAlignment.END, spacing=2)
        profile_block = ft.Column(
            [ft.Text(name, color=TEXT, size=15), ft.Text(f"Вес: {weight} кг · Рост: {height} см", color=SUBTEXT, size=14)],
            horizontal_alignment=ft.CrossAxisAlignment.END, spacing=2,
        )
        right_column = ft.Column([calendar_row, profile_block], horizontal_alignment=ft.CrossAxisAlignment.END, spacing=4)

        title_text = ft.Text("GYM BRO", color=ACCENT, size=24, weight=ft.FontWeight.BOLD)
        header = ft.Container(
            content=ft.Row([title_text, ft.Container(expand=True), right_column], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=HEADER_BG, padding=16, border_radius=8, border=ft.border.only(bottom=ft.BorderSide(3, ACCENT)),
        )

        nav_card = card_section(
            "ГЛАВНОЕ МЕНЮ",
            [
                sports_button("Профиль", lambda e: show_profile(), text_size=16, accent=ACCENT),
                sports_button("Настройки упражнений", lambda e: show_exercise_settings(), text_size=16, accent=ACCENT),
                sports_button("Расчёт", lambda e: show_calculation(), text_size=16, accent=ACCENT),
                sports_button("ДНИ", lambda e: show_days_list(), text_size=16, accent=ACCENT),
                sports_button("ДНЕВНИК", lambda e: show_diary(), text_size=16, accent=ACCENT),
                sports_button("ОТЛАДКА", lambda e: show_debug(), text_size=16, accent=ACCENT),
            ],
            padding=20, accent=ACCENT, card_bg=CARD_BG,
        )
        nav_card.content.spacing = 14
        main_content.controls.extend([header, nav_card])
        page.update()

    def show_day_page():
        day = current_day_str[0]
        main_content.controls.clear()
        back_btn = ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ACCENT, on_click=lambda e: show_main())
        title = ft.Text(f"Тренировка · {day}", color=TEXT, size=20, weight=ft.FontWeight.BOLD)
        header = ft.Container(
            content=ft.Row([back_btn, title], alignment=ft.MainAxisAlignment.START, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor=HEADER_BG, padding=12, border_radius=8,
        )

        exercise_list = ft.Column(spacing=12)
        templates = get_exercise_templates(data)
        day_data = get_day_data(data, day)
        order_names = list(templates) + [x for x in sorted(day_data.keys()) if x not in templates]
        all_names = set(order_names)

        def build_list():
            exercise_list.controls.clear()
            day_data = get_day_data(data, day)
            order = list(get_exercise_templates(data)) + [x for x in sorted(day_data.keys()) if x not in get_exercise_templates(data)]
            for name in order:
                stats = day_data.get(name, {"weight": "", "sets": "", "reps": ""})
                w = styled_input("Вес", stats.get("weight", ""), width=90, accent=ACCENT, text_color=TEXT)
                s = styled_input("Подх.", stats.get("sets", ""), width=70, accent=ACCENT, text_color=TEXT)
                r = styled_input("Повт.", stats.get("reps", ""), width=70, accent=ACCENT, text_color=TEXT)

                def save_ex(e, n=name, wg=w, st=s, rp=r):
                    add_or_update_exercise(data, day, n, float(wg.value or 0), int(st.value or 0), int(rp.value or 0))
                    snack(f"{n} сохранено")
                    build_list()

                # Упражнение столбиком: название, затем строка вес/подх/повт и кнопка
                block = ft.Container(
                    content=ft.Column(
                        [
                            ft.Text(name, color=ACCENT, size=14, weight=ft.FontWeight.BOLD),
                            ft.Row([w, s, r, d6_button("💾 Сохранить", save_ex, accent=ACCENT)], alignment=ft.MainAxisAlignment.START, wrap=True),
                        ],
                        spacing=6,
                        horizontal_alignment=ft.CrossAxisAlignment.START,
                    ),
                    padding=10,
                    bgcolor=CARD_BG,
                    border_radius=8,
                    border=ft.border.all(1, ft.Colors.with_opacity(0.2, ACCENT)),
                )
                exercise_list.controls.append(block)
            page.update()

        build_list()

        def add_custom(e):
            name = new_name.value.strip()
            if name:
                add_exercise_template(data, name)
                all_names.add(name)
                new_name.value = ""
                build_list()
                snack("Упражнение добавлено")

        new_name = styled_input("Новое упражнение (добавить в день)", accent=ACCENT, text_color=TEXT)
        add_btn = d6_button("➕ Добавить упражнение в этот день", add_custom, accent=ACCENT)

        main_content.controls.extend([
            header,
            ft.Divider(height=12, color=ft.Colors.with_opacity(0.2, ACCENT)),
            new_name, add_btn,
            ft.Divider(height=8, color=ft.Colors.with_opacity(0.3, ACCENT)),
            ft.Text("Упражнения", color=ACCENT, size=14, weight=ft.FontWeight.BOLD),
            exercise_list,
        ])
        page.update()

    def show_profile():
        main_content.controls.clear()
        user = data.get("user", {})
        name_in = styled_input("Имя", user.get("name", ""), accent=ACCENT, text_color=TEXT)
        age_in = styled_input("Возраст", user.get("age", ""), accent=ACCENT, text_color=TEXT)
        weight_in = styled_input("Вес (кг)", user.get("weight", ""), accent=ACCENT, text_color=TEXT)
        height_in = styled_input("Рост (см)", user.get("height", ""), accent=ACCENT, text_color=TEXT)

        def save_profile(e):
            data["user"] = {"name": name_in.value or "", "age": age_in.value or "", "weight": weight_in.value or "", "height": height_in.value or ""}
            save_data(data)
            snack("Профиль сохранён")

        back_btn = ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ACCENT, on_click=lambda e: show_main())
        header = ft.Container(
            content=ft.Row([back_btn, ft.Text("Профиль", color=TEXT, size=20, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.START),
            bgcolor=HEADER_BG, padding=12, border_radius=8,
        )
        form_card = card_section("Личные данные", [name_in, age_in, weight_in, height_in, sports_button("Сохранить профиль", save_profile, accent=ACCENT)], accent=ACCENT, card_bg=CARD_BG)
        main_content.controls.extend([header, form_card])
        page.update()

    def show_exercise_settings():
        main_content.controls.clear()
        new_ex_input = styled_input("Название упражнения", accent=ACCENT, text_color=TEXT)
        list_col = ft.Column(spacing=6)

        def refresh_list():
            list_col.controls.clear()
            for name in get_exercise_templates(data):
                def remove(e, n=name):
                    remove_exercise_template(data, n)
                    refresh_list()
                    snack(f"Удалено: {n}")
                list_col.controls.append(
                    ft.Row([ft.Text(name, color=TEXT), ft.IconButton(icon=ft.Icons.DELETE, icon_color=ACCENT, on_click=remove)], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                )
            page.update()

        def add_new(e):
            name = new_ex_input.value.strip()
            if name:
                add_exercise_template(data, name)
                new_ex_input.value = ""
                refresh_list()
                snack(f"Добавлено: {name}")

        def clear_all(e):
            def do_clear(_):
                clear_all_exercise_templates(data)
                refresh_list()
                dialog.open = False
                page.update()
                snack("Все упражнения удалены")
            dialog.actions = [ft.TextButton("Отмена", on_click=lambda _: (setattr(dialog, "open", False), page.update())), ft.TextButton("Очистить всё", on_click=do_clear)]
            dialog.open = True
            page.update()

        dialog = ft.AlertDialog(
            title=ft.Text("Очистить все упражнения?"),
            content=ft.Text("Будут удалены все прописанные названия упражнений. Данные по дням не затрагиваются."),
            actions=[],
        )
        page.overlay.append(dialog)

        refresh_list()

        back_btn = ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ACCENT, on_click=lambda e: show_main())
        header = ft.Container(
            content=ft.Row([back_btn, ft.Text("Настройки упражнений", color=TEXT, size=20, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.START),
            bgcolor=HEADER_BG, padding=12, border_radius=8,
        )
        body = card_section(
            "Упражнения в каждом дне календаря",
            [
                ft.Text("Добавьте названия — они появятся во всех днях.", color=SUBTEXT, size=12),
                new_ex_input,
                sports_button("Добавить упражнение", add_new, accent=ACCENT),
                ft.Text("Список:", color=ACCENT, size=12, weight=ft.FontWeight.BOLD),
                list_col,
                sports_button("ОЧИСТИТЬ", clear_all, text_size=14, accent=ACCENT),
            ],
            accent=ACCENT, card_bg=CARD_BG,
        )
        main_content.controls.extend([header, body])
        page.update()

    def show_calculation():
        main_content.controls.clear()
        total = total_days_trained(data)
        first_day, first_lines = get_first_workout_summary(data)
        percent, phrase = stronger_percent_and_phrase(data)
        user = data.get("user", {})

        def clear_stats(e):
            def do_clear(_):
                clear_statistics_keep_profile(data)
                dialog.open = False
                page.update()
                show_calculation()
                snack("Статистика очищена (имя, вес, возраст сохранены)")
            dialog.actions = [ft.TextButton("Отмена", on_click=lambda _: (setattr(dialog, "open", False), page.update())), ft.TextButton("Очистить", on_click=do_clear)]
            dialog.open = True
            page.update()

        dialog = ft.AlertDialog(
            title=ft.Text("Очистить статистику?"),
            content=ft.Text("Будут удалены все дни и записи тренировок. Имя, вес и возраст останутся."),
            actions=[],
        )
        page.overlay.append(dialog)

        back_btn = ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ACCENT, on_click=lambda e: show_main())
        header = ft.Container(
            content=ft.Row([back_btn, ft.Text("Расчёт", color=TEXT, size=20, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.START),
            bgcolor=HEADER_BG, padding=12, border_radius=8,
        )
        stats = [
            ft.Text("Количество тренировок", color=ACCENT, size=12, weight=ft.FontWeight.BOLD),
            ft.Text(str(total), color=TEXT, size=28, weight=ft.FontWeight.BOLD),
            ft.Divider(height=1, color=ft.Colors.with_opacity(0.2, ACCENT)),
            ft.Text("Мои данные", color=ACCENT, size=12, weight=ft.FontWeight.BOLD),
            ft.Text(f"Вес: {user.get('weight', '—')} кг · Рост: {user.get('height', '—')} см", color=TEXT),
        ]
        if first_day:
            stats.extend([ft.Divider(height=1), ft.Text("Первая тренировка", color=ACCENT, size=12, weight=ft.FontWeight.BOLD), ft.Text(f"Дата: {first_day}", color=TEXT)] + [ft.Text(line, color=SUBTEXT, size=12) for line in first_lines])
        stats.extend([
            ft.Divider(height=1),
            ft.Text("Прирост к прошлой тренировке", color=ACCENT, size=12, weight=ft.FontWeight.BOLD),
            ft.Text(f"{percent:+d}%" if percent is not None else "—", color=TEXT, size=22, weight=ft.FontWeight.BOLD),
            ft.Text(phrase, color=SUBTEXT, size=13, italic=True),
            sports_button("ОЧИСТИТЬ", clear_stats, text_size=14, accent=ACCENT),
        ])
        calc_card = card_section("Статистика", stats, accent=ACCENT, card_bg=CARD_BG)
        main_content.controls.extend([header, calc_card])
        page.update()

    def show_days_list():
        main_content.controls.clear()
        days = get_days_with_trainings(data)

        back_btn = ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ACCENT, on_click=lambda e: show_main())
        header = ft.Container(
            content=ft.Row([back_btn, ft.Text("Дни с тренировками", color=TEXT, size=20, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.START),
            bgcolor=HEADER_BG, padding=12, border_radius=8,
        )

        list_col = ft.Column(spacing=8)

        def refresh():
            list_col.controls.clear()
            for day in get_days_with_trainings(data):
                def open_day(e, d=day):
                    current_day_str[0] = d
                    show_day_page()

                def remove_day(e, d=day):
                    delete_day(data, d)
                    refresh()
                    snack(f"День {d} удалён")

                list_col.controls.append(
                    ft.Container(
                        content=ft.Row(
                            [
                                ft.TextButton(content=ft.Text(day, color=TEXT, size=16), on_click=open_day),
                                ft.IconButton(icon=ft.Icons.DELETE_OUTLINE, icon_color=ACCENT, tooltip="Удалить день", on_click=remove_day),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        bgcolor=CARD_BG,
                        padding=12,
                        border_radius=8,
                    )
                )
            page.update()

        refresh()
        hint = ft.Text("Нажмите на дату — открыть день. Иконка — удалить день.", color=SUBTEXT, size=12)
        if not get_days_with_trainings(data):
            list_col.controls.append(ft.Text("Нет дней с тренировками.", color=SUBTEXT, size=14))
        main_content.controls.extend([header, hint, list_col])
        page.update()

    def build_diary_text():
        lines = ["=== GUM BRO · ДНЕВНИК ===\n"]
        user = data.get("user", {})
        lines.append(f"Пользователь: {user.get('name', '—')}, вес {user.get('weight', '—')} кг, рост {user.get('height', '—')} см\n")
        for day in sorted(data.get("days", {}).keys()):
            exercises = data["days"][day]
            if not exercises:
                continue
            lines.append(f"--- {day} ---\n")
            for name, st in exercises.items():
                w, s, r = st.get("weight", 0), st.get("sets", 0), st.get("reps", 0)
                lines.append(f"  {name}: вес {w}, подходы {s}, повторения {r}\n")
            lines.append("\n")
        return "".join(lines)

    def show_diary():
        main_content.controls.clear()
        text = build_diary_text()

        back_btn = ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ACCENT, on_click=lambda e: show_main())
        header = ft.Container(
            content=ft.Row([back_btn, ft.Text("Дневник", color=TEXT, size=20, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.START),
            bgcolor=HEADER_BG, padding=12, border_radius=8,
        )

        diary_field = ft.TextField(
            value=text,
            multiline=True,
            read_only=True,
            min_lines=20,
            max_lines=30,
            border_color=ft.Colors.with_opacity(0.3, ACCENT),
            bgcolor=CARD_BG,
            color=TEXT,
        )

        def save_to_file(e):
            try:
                with open("gum_bro_diary.txt", "w", encoding="utf-8") as f:
                    f.write(build_diary_text())
                snack("Сохранено в gum_bro_diary.txt")
            except Exception as ex:
                snack(f"Ошибка: {ex}")

        main_content.controls.extend([
            header,
            card_section("Текстовый дневник записей", [diary_field, sports_button("Сохранить в файл (gum_bro_diary.txt)", save_to_file, accent=ACCENT)], accent=ACCENT, card_bg=CARD_BG),
        ])
        page.update()

    def show_debug():
        main_content.controls.clear()
        s = get_app_settings(data)
        bg_in = styled_input("Цвет фона", s.get("bg", ""), accent=ACCENT, text_color=TEXT)
        accent_in = styled_input("Цвет кнопок/акцента", s.get("accent", ""), accent=ACCENT, text_color=TEXT)

        def save_theme(e):
            set_app_settings(data, {"bg": bg_in.value or DEFAULT_APP_SETTINGS["bg"], "accent": accent_in.value or DEFAULT_APP_SETTINGS["accent"]})
            apply_theme()
            snack("Тема сохранена")
            show_debug()

        def reset_app(e):
            def do_reset(_):
                reset_all_data(data)
                apply_theme()
                dialog.open = False
                page.update()
                show_main()
                snack("Все данные и настройки сброшены")
            dialog.actions = [ft.TextButton("Отмена", on_click=lambda _: (setattr(dialog, "open", False), page.update())), ft.TextButton("RESET", on_click=do_reset)]
            dialog.open = True
            page.update()

        dialog = ft.AlertDialog(
            title=ft.Text("Сбросить приложение?"),
            content=ft.Text("Будет удалена вся память: профиль, дни, упражнения, настройки. Нельзя отменить."),
            actions=[],
        )
        page.overlay.append(dialog)

        back_btn = ft.IconButton(icon=ft.Icons.ARROW_BACK, icon_color=ACCENT, on_click=lambda e: show_main())
        header = ft.Container(
            content=ft.Row([back_btn, ft.Text("ОТЛАДКА", color=TEXT, size=20, weight=ft.FontWeight.BOLD)], alignment=ft.MainAxisAlignment.START),
            bgcolor=HEADER_BG, padding=12, border_radius=8,
        )
        body = card_section(
            "Тонкие настройки",
            [
                ft.Text("Цвета в формате #RRGGBB (например #0D1117)", color=SUBTEXT, size=12),
                bg_in,
                accent_in,
                sports_button("Применить цвета", save_theme, accent=ACCENT),
                ft.Divider(height=1),
                sports_button("RESET — сбросить всё", reset_app, text_size=14, accent=ACCENT),
            ],
            accent=ACCENT, card_bg=CARD_BG,
        )
        main_content.controls.extend([header, body])
        page.update()

    page.add(main_content)
    show_main()

if __name__ == "__main__":
    ft.app(target=main)
