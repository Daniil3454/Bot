import json
import os
from datetime import datetime, timedelta

DATA_FILE = "events.json"


def load_events():
    """Завантажує події з файлу JSON. Якщо файл порожній або відсутній, повертає порожній список."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, IOError):
        return []


def save_events(events):
    """Зберігає поточний список подій у файл JSON."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(events, file, ensure_ascii=False, indent=4)
    except IOError:
        print("Помилка: Не вдалося зберегти дані у файл.")


def validate_date(date_text):
    """Перевіряє правильність формату дати (РРРР-ММ-ДД)."""
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_time(time_text):
    """Перевіряє правильність формату часу (ГГ:ХХ)."""
    try:
        datetime.strptime(time_text, "%H:%M")
        return True
    except ValueError:
        return False


def check_conflict(events, date, start_time, duration, skip_index=None):
    """
    Перевіряє, чи не перетинається нова подія за часом з існуючими.
    skip_index використовується при редагуванні, щоб не порівнювати подію саму з собою.
    """
    new_start = datetime.strptime(f"{date} {start_time}", "%Y-%m-%d %H:%M")
    new_end = new_start + timedelta(minutes=int(duration))

    for idx, ev in enumerate(events):
        if skip_index is not None and idx == skip_index:
            continue
        
        if ev["date"] == date:
            curr_start = datetime.strptime(f"{ev['date']} {ev['start_time']}", "%Y-%m-%d %H:%M")
            curr_end = curr_start + timedelta(minutes=int(ev["duration"]))
            
           
            if max(new_start, curr_start) < min(new_end, curr_end):
                return ev  
    return None


def show_help():
    """Виводить список усіх доступних команд."""
    print("\nДоступні команди бота:")
    print("1. додати - Додати нову подію")
    print("2. показати - Показати всі події")
    print("3. тиждень - Показати події на поточний тиждень")
    print("4. фільтр - Фільтрувати події (за датою, періодом, категорією, текстом)")
    print("5. редагувати - Змінити існуючу подію")
    print("6. видалити - Видалити подію")
    print("7. сьогодні - Показати події на сьогодні")
    print("8. завтра - Показати події на завтра")
    print("9. найближча - Показати найближчу майбутню подію")
    print("10. допомога - Вивести список команд")
    print("11. вийти - Завершити роботу програми")


def add_event(events):
    """Функція для інтерактивного додавання нової події користувачем."""
    print("\n--- Додавання нової події ---")
    name = input("Введіть назву події: ").strip()
    
    while True:
        date = input("Введіть дату (РРРР-ММ-ДД): ").strip()
        if validate_date(date):
            break
        print("Некоректний формат дати! Спробуйте ще раз.")

    while True:
        start_time = input("Введіть час початку (ГГ:ХХ): ").strip()
        if validate_time(start_time):
            break
        print("Некоректний формат часу! Спробуйте ще раз.")

    while True:
        try:
            duration = int(input("Введіть тривалість події у хвилинах: "))
            if duration > 0:
                break
            print("Тривалість має бути більшою за 0.")
        except ValueError:
            print("Будь ласка, введіть ціле число.")

    category = input("Введіть категорію або короткий опис: ").strip()

    
    conflict = check_conflict(events, date, start_time, duration)
    if conflict:
        print(f"\n⚠️ ПОПЕРЕДЖЕННЯ: Виявлено конфлікт часу з подією '{conflict['name']}' ({conflict['start_time']})!")
        confirm = input("Все одно додати цю подію? (так/ні): ").strip().lower()
        if confirm != "так":
            print("Додавання події скасовано.")
            return

    new_event = {
        "name": name,
        "date": date,
        "start_time": start_time,
        "duration": duration,
        "category": category
    }
    
    events.append(new_event)
    save_events(events)
    print(f"Подію '{name}' успішно додано!")


def display_events(event_list):
    """Універсальна функція для красивого виведення списку подій."""
    if not event_list:
        print("Подій не знайдено.")
        return
    
    print("\n" + "="*60)
    for idx, ev in enumerate(event_list):
        print(f"[{idx}] {ev['date']} | {ev['start_time']} ({ev['duration']} хв) | {ev['name']} [{ev['category']}]")
    print("="*60)


def filter_events(events):
    """Функція для фільтрації подій за різними критеріями."""
    print("\nОберіть варіант фільтрації:")
    print("1 - На конкретну дату")
    print("2 - За період між двома датами")
    print("3 - За категорією")
    print("4 - Пошук за словом у назві/описі")
    choice = input("Ваш вибір: ").strip()

    filtered = []
    if choice == "1":
        date = input("Введіть дату (РРРР-ММ-ДД): ").strip()
        filtered = [e for e in events if e["date"] == date]
    elif choice == "2":
        start = input("Введіть початкову дату (РРРР-ММ-ДД): ").strip()
        end = input("Введіть кінцеву дату (РРРР-ММ-ДД): ").strip()
        if validate_date(start) and validate_date(end):
            filtered = [e for e in events if start <= e["date"] <= end]
        else:
            print("Некоректний формат дат.")
            return
    elif choice == "3":
        cat = input("Введіть категорію для пошуку: ").strip().lower()
        filtered = [e for e in events if cat in e["category"].lower()]
    elif choice == "4":
        keyword = input("Введіть ключове слово: ").strip().lower()
        filtered = [e for e in events if keyword in e["name"].lower() or keyword in e["category"].lower()]
    else:
        print("Невірний вибір.")
        return

    display_events(filtered)


def show_week_events(events):
    """Показує події на найближчі 7 днів від сьогоднішньої дати."""
    today = datetime.now().date()
    end_of_week = today + timedelta(days=7)
    
    filtered = []
    for e in events:
        if validate_date(e["date"]):
            ev_date = datetime.strptime(e["date"], "%Y-%m-%d").date()
            if today <= ev_date <= end_of_week:
                filtered.append(e)
                
    print(f"\n--- Події на тиждень ({today} - {end_of_week}) ---")
    display_events(filtered)


def show_reminders(events, day_type):
    """Виводить події на сьогодні або на завтра."""
    target_date = datetime.now().date()
    if day_type == "tomorrow":
        target_date += timedelta(days=1)
        
    date_str = target_date.strftime("%Y-%m-%d")
    filtered = [e for e in events if e["date"] == date_str]
    
    print(f"\n--- Події на {day_type} ({date_str}) ---")
    display_events(filtered)


def show_nearest_event(events):
    """Знаходить та виводить одну найближчу майбутню подію."""
    now = datetime.now()
    future_events = []
    
    for e in events:
        try:
            ev_dt = datetime.strptime(f"{e['date']} {e['start_time']}", "%Y-%m-%d %H:%M")
            if ev_dt >= now:
                future_events.append((ev_dt, e))
        except ValueError:
            continue
            
    if not future_events:
        print("\nМайбутніх подій не заплановано.")
        return
        
  
    future_events.sort(key=lambda x: x[0])
    nearest = future_events[0][1]
    print("\n--- Найближча подія ---")
    display_events([nearest])


def edit_event(events):
    """Дозволяє змінити будь-яке поле існуючої події."""
    print("\n--- Редагувати подію ---")
    display_events(events)
    if not events:
        return
        
    try:
        idx = int(input("Введіть номер [індекс] події для редагування: "))
        if idx < 0 or idx >= len(events):
            print("Невірний індекс.")
            return
    except ValueError:
        print("Введіть число.")
        return

    ev = events[idx]
    print(f"Редагуємо подію: {ev['name']}")
    
    new_name = input(f"Нова назва ({ev['name']}): ").strip() or ev['name']
    
    while True:
        new_date = input(f"Нова дата ({ev['date']}): ").strip() or ev['date']
        if validate_date(new_date):
            break
        print("Некоректний формат дати!")

    while True:
        new_time = input(f"Новий час початку ({ev['start_time']}): ").strip() or ev['start_time']
        if validate_time(new_time):
            break
        print("Некоректний формат часу!")

    while True:
        new_dur_input = input(f"Нова тривалість у хв ({ev['duration']}): ").strip()
        if not new_dur_input:
            new_duration = ev['duration']
            break
        try:
            new_duration = int(new_dur_input)
            if new_duration > 0:
                break
            print("Тривалість має бути більшою за 0.")
        except ValueError:
            print("Введіть ціле число.")

    new_cat = input(f"Нова категорія ({ev['category']}): ").strip() or ev['category']

   
    conflict = check_conflict(events, new_date, new_time, new_duration, skip_index=idx)
    if conflict:
        print(f"\n⚠️ ПОПЕРЕДЖЕННЯ: Зміни створюють конфлікт з подією '{conflict['name']}' ({conflict['start_time']})!")
        confirm = input("Все одно зберегти зміни? (так/ні): ").strip().lower()
        if confirm != "так":
            print("Редагування скасовано.")
            return


    ev['name'] = new_name
    ev['date'] = new_date
    ev['start_time'] = new_time
    ev['duration'] = new_duration
    ev['category'] = new_cat

    save_events(events)
    print("Подію успішно оновлено!")


