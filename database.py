import json
import os
from datetime import datetime

DATA_FILE = "fitness_data.json"

DEFAULT_APP_SETTINGS = {
    "bg": "#0D1117",
    "header_bg": "#161B22",
    "accent": "#E63946",
    "card_bg": "#252A33",
}

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            d = json.load(f)
        d.setdefault("app_settings", DEFAULT_APP_SETTINGS.copy())
        d.setdefault("exercise_templates", [])
        d.setdefault("days", {})
        d.setdefault("user", {})
        return d
    return {
        "user": {},
        "days": {},
        "exercise_templates": [],
        "app_settings": DEFAULT_APP_SETTINGS.copy(),
    }

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def get_app_settings(data):
    return data.get("app_settings", DEFAULT_APP_SETTINGS.copy())

def set_app_settings(data, settings):
    data["app_settings"] = {**DEFAULT_APP_SETTINGS, **settings}
    save_data(data)

def get_day_data(data, day=None):
    if day is None:
        day = datetime.now().strftime("%Y-%m-%d")
    if day not in data["days"]:
        data["days"][day] = {}
    return data["days"][day]

def add_or_update_exercise(data, day, name, weight=0, sets=0, reps=0):
    day_data = get_day_data(data, day)
    day_data[name] = {"weight": weight, "sets": sets, "reps": reps}
    save_data(data)

def delete_exercise(data, day, name):
    day_data = get_day_data(data, day)
    if name in day_data:
        del day_data[name]
        save_data(data)

def get_exercise_templates(data):
    return data.get("exercise_templates", [])

def set_exercise_templates(data, names):
    data["exercise_templates"] = list(names)
    save_data(data)

def add_exercise_template(data, name):
    name = name.strip()
    if name and name not in data.get("exercise_templates", []):
        data.setdefault("exercise_templates", []).append(name)
        save_data(data)

def remove_exercise_template(data, name):
    if name in data.get("exercise_templates", []):
        data["exercise_templates"].remove(name)
        save_data(data)

def clear_all_exercise_templates(data):
    data["exercise_templates"] = []
    save_data(data)

def clear_statistics_keep_profile(data):
    """Удаляет всю статистику (дни, тренировки), сохраняет имя, вес, возраст."""
    user = data.get("user", {})
    data["user"] = {
        "name": user.get("name", ""),
        "weight": user.get("weight", ""),
        "age": user.get("age", ""),
    }
    data["days"] = {}
    save_data(data)

def get_days_with_trainings(data):
    """Дни, в которых есть хотя бы одно упражнение (записаны данные)."""
    return sorted(
        day for day, exercises in data.get("days", {}).items()
        if exercises
    )

def delete_day(data, day):
    if day in data.get("days", {}):
        del data["days"][day]
        save_data(data)

def reset_all_data(data):
    """Полный сброс: всё в начальное состояние, настройки приложения по умолчанию."""
    data["user"] = {}
    data["days"] = {}
    data["exercise_templates"] = []
    data["app_settings"] = DEFAULT_APP_SETTINGS.copy()
    save_data(data)

def first_training_day(data):
    if data.get("days"):
        return min(data["days"].keys())
    return None

def total_days_trained(data):
    return len(data.get("days", {}))

def get_sorted_days(data):
    return sorted(data.get("days", {}).keys())

def get_last_two_workout_days(data):
    days = get_sorted_days(data)
    if len(days) >= 2:
        return days[-2], days[-1]
    if len(days) == 1:
        return None, days[0]
    return None, None
