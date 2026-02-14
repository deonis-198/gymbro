import random
from database import get_last_two_workout_days, get_day_data

def get_random_motivation():
    phrases = [
        "Ты силён, продолжай в том же духе!",
        "Каждая тренировка делает тебя сильнее!",
        "Не останавливайся — твой прогресс виден!",
        "Ты растешь с каждой тренировкой!",
        "Давай, ты справишься с этим днём!",
    ]
    return random.choice(phrases)

def _workout_volume(day_data):
    """Объём тренировки: сумма вес*подходы*повторения по всем упражнениям."""
    total = 0
    for stats in day_data.values():
        w = float(stats.get("weight", 0) or 0)
        s = int(stats.get("sets", 0) or 0)
        r = int(stats.get("reps", 0) or 0)
        total += w * s * r
    return total

def calculate_progress(data):
    """Старый расчёт прогресса по весам (оставлен для совместимости)."""
    start_weight = None
    latest_weight = None
    for day in sorted(data.get("days", {}).keys()):
        for ex, stats in data["days"][day].items():
            if start_weight is None:
                start_weight = stats.get("weight", 0)
            latest_weight = stats.get("weight", 0)
    if start_weight and latest_weight:
        return round((latest_weight - start_weight) / max(start_weight, 1) * 100)
    return 0

def stronger_percent_and_phrase(data):
    """
    Сравнивает последнюю тренировку с предыдущей по объёму.
    Возвращает (percent_change, motivational_phrase).
    """
    prev_day, last_day = get_last_two_workout_days(data)
    if not last_day:
        return None, "Пока нет тренировок. Записывай упражнения — потом увидишь, на сколько % стал сильнее!"

    last_data = get_day_data(data, last_day)
    last_volume = _workout_volume(last_data)

    if not prev_day:
        return None, "Первая тренировка записана. Вперёд к новым результатам! Следующий расчёт покажет твой прирост силы."

    prev_data = get_day_data(data, prev_day)
    prev_volume = _workout_volume(prev_data)

    if prev_volume == 0:
        if last_volume > 0:
            return 100, "Ты начал записывать объём! Молодец, продолжай в том же духе — ты стал сильнее!"
        return 0, "Добавь вес, подходы и повторения в упражнения, чтобы увидеть расчёт прироста силы."

    percent = round((last_volume - prev_volume) / prev_volume * 100)
    if percent > 0:
        phrase = f"Молодец, продолжай! Ты стал сильнее на {percent}% по сравнению с прошлой тренировкой!"
    elif percent < 0:
        phrase = f"По объёму −{abs(percent)}% к прошлой тренировке. Не сдавайся — бывают такие дни, главное регулярность!"
    else:
        phrase = "Объём как на прошлой тренировке. Держи темп — следующий раз попробуй чуть больше!"
    return percent, phrase

def get_first_workout_summary(data):
    """Краткое описание первой тренировки: дата и упражнения с весами."""
    from database import first_training_day
    day = first_training_day(data)
    if not day:
        return None, []
    day_data = get_day_data(data, day)
    lines = []
    for name, stats in day_data.items():
        w = stats.get("weight", 0) or 0
        s = stats.get("sets", 0) or 0
        r = stats.get("reps", 0) or 0
        lines.append(f"{name}: вес {w}, подходы {s}, повторения {r}")
    return day, lines
