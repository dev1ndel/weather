import tkinter as tk
from tkinter import messagebox
import requests
from datetime import datetime

# ВСТАВЬ СЮДА СВОЙ КЛЮЧ!
API_KEY = "59b924de1e40478a430ead5022c3ba64"

def get_weather():
    city = city_entry.get().strip()
    if not city:
        messagebox.showwarning("Внимание", "Введи город, я не угадываю!")
        return

    try:
        # 1. Переводим название города в координаты
        geo_url = f"http://api.openweathermap.org/geo/1.0/direct?q={city}&limit=1&appid={API_KEY}"
        geo_res = requests.get(geo_url).json()
        
        if not geo_res:
            messagebox.showerror("Ошибка", f"Город '{city}' не найден. Проверь название!")
            return
            
        lat = geo_res[0]['lat']
        lon = geo_res[0]['lon']
        found_city = geo_res[0].get('local_names', {}).get('ru', geo_res[0].get('name', city))
        
        # 2. Текущая погода
        current_url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric&lang=ru"
        current_res = requests.get(current_url).json()
        
        temp = current_res['main']['temp']
        humidity = current_res['main']['humidity']
        wind = current_res['wind']['speed']
        desc = current_res['weather'][0]['description'].capitalize()
        
        # 3. Прогноз на несколько часов (шаг 3 часа)
        forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={API_KEY}&units=metric&lang=ru&cnt=5"
        forecast_res = requests.get(forecast_url).json()
        
        # Формируем текст
        result_text = f"--- Погода в {found_city} сейчас ---\n"
        result_text += f"🌡️ {temp}°C | 💧 {humidity}% | 💨 {wind} м/с\n"
        result_text += f"🌤️ {desc}\n\n"
        result_text += "--- Прогноз на ближайшие часы ---\n"
        
        # Перебираем список прогноза
        for item in forecast_res['list']:
            # Переводим время из Unix-формата в нормальное
            dt = datetime.fromtimestamp(item['dt'])
            time_str = dt.strftime("%H:%M")
            
            f_temp = item['main']['temp']
            f_desc = item['weather'][0]['description'].capitalize()
            
            result_text += f"🕒 {time_str}: {f_temp}°C, {f_desc}\n"

        # Выводим в текстовое поле (вместо Label)
        text_area.config(state="normal") # Разрешаем редактирование
        text_area.delete("1.0", tk.END)  # Очищаем старое
        text_area.insert(tk.END, result_text) # Вставляем новое
        text_area.config(state="disabled") # Запрещаем редактировать руками
        
    except requests.exceptions.ConnectionError:
        messagebox.showerror("Ошибка", "Нет интернета! Проверь подключение.")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Что-то сломалось: {e}")

# --- Настройка окна ---
root = tk.Tk()
root.title("Погода + Прогноз")
root.geometry("380x500")
root.resizable(False, False)

title_label = tk.Label(root, text="Погодное приложение", font=("Arial", 16, "bold"))
title_label.pack(pady=10)

tk.Label(root, text="Введи город (можно на русском):").pack()
city_entry = tk.Entry(root, font=("Arial", 12), width=25)
city_entry.pack(pady=5)

btn = tk.Button(root, text="Узнать!", command=get_weather, font=("Arial", 12), bg="#2196F3", fg="white")
btn.pack(pady=10)

# Используем Text (с полосой прокрутки) вместо Label, чтобы влезло много текста
frame = tk.Frame(root)
frame.pack(pady=10, padx=10, fill="both", expand=True)

scrollbar = tk.Scrollbar(frame)
scrollbar.pack(side="right", fill="y")

text_area = tk.Text(frame, font=("Arial", 11), wrap="word", yscrollcommand=scrollbar.set, state="disabled", bg="#f0f0f0", bd=0)
text_area.pack(side="left", fill="both", expand=True)
scrollbar.config(command=text_area.yview)

root.mainloop()