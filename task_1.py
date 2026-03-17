import requests
import psutil
import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext

# настройки
HEADERS_GITHUB = {
    'User-Agent': 'Python-App/1.0',
    'Accept': 'application/vnd.github.v3+json'
}

# первая прога
URLS = [
    "https://github.com/",
    "https://www.binance.com/en",
    "https://tomtit.tomsk.ru/",
    "https://jsonplaceholder.typicode.com/",
    "https://moodle.tomtit-tomsk.ru/"
]


def check_website(url):
    try:
        response = requests.get(url, timeout=5)
        status_code = response.status_code

        match status_code:
            case 200:
                status = "доступен"
            case 403:
                status = "вход запрещён"
            case 404:
                status = "не найден"
            case _ if 500 <= status_code < 600:
                status = "ошибка сервера"
            case _:
                status = f"код {status_code}"

        return f"{url} - {status} - {status_code}"

    except requests.exceptions.ConnectionError:
        return f"{url} - не доступно"
    except requests.exceptions.Timeout:
        return f"{url} - временно недоступен"
    except Exception:
        return f"{url} - ошибка"


def check_all_websites():
    results = []
    results.append("~" * 27)
    results.append("проверка доступности сайтов")
    results.append("~" * 27)

    for url in URLS:
        results.append(check_website(url))

    results.append("~" * 27)
    results.append("проверка завершена")

    return "\n".join(results)


# вторая программа
def get_system_info():
    try:
        results = []
        results.append("~" * 17)
        results.append("СИСТЕМНЫЙ МОНИТОР")
        results.append("~" * 17)

        cpu = psutil.cpu_percent(interval=1)  # для cpu
        results.append(f"CPU {cpu}%")

        memory = psutil.virtual_memory()  # для ram
        ram_percent = memory.percent
        ram_used = memory.used // (1024 ** 3)
        ram_total = memory.total // (1024 ** 3)
        results.append(f"RAM {ram_used} гб / {ram_total} гб ({ram_percent})")

        disk = psutil.disk_usage('C:\\')
        disk_percent = disk.percent
        disk_used = disk.used // (1024 ** 3)
        disk_total = disk.total // (1024 ** 3)
        results.append(f"Диск {disk_used} гб / {disk_total} гб ({disk_percent})")

        return "\n".join(results)

    except Exception as e:
        return f"[ошибка при сборе данных: {e}]"


# третья прога
def load_currencies():
    try:
        url = "https://www.cbr-xml-daily.ru/daily_json.js"
        response = requests.get(url, timeout=10)
        response.encoding = 'utf-8'
        data = response.json()
        return data['Valute']
    except Exception:
        return None


def get_all_currencies_text():
    currencies = load_currencies()
    if not currencies:
        return f"данных о валютах нет"

    result = []
    result.append("~" * 60)
    result.append(f"{'код':<6} {'название':<40} {'курс':<15} {'номинал':<10}")
    result.append("~" * 60)

    for code, data in currencies.items():
        name_short = data['Name'][:38] + ".." if len(data['Name']) > 38 else data['Name']
        result.append(f"{code:<6} {name_short:<40} {data['Value']:<15.2f} {data['Nominal']:<10}")

    result.append("~" * 60)
    return "\n".join(result)


def find_currency_by_code_text(code):
    currencies = load_currencies()
    if not currencies:
        return "не удалось загрузить данные о валютах"

    code = code.upper()
    if code in currencies:
        data = currencies[code]
        return f"{code}: {data['Name']} - {data['Value']} руб. за {data['Nominal']} ед."
    else:
        return f"валюта с кодом {code} не найдена"


# четвёртая прога
def get_user_profile_text(username):
    try:
        url = f"https://api.github.com/users/{username}"
        response = requests.get(url, headers=HEADERS_GITHUB, timeout=10)

        if response.status_code == 200:
            data = response.json()
            result = []
            result.append("\n" + "~" * 35)
            result.append(f"имя: {data.get('name', 'не указано')}")
            result.append(f"ссылка: {data.get('html_url', 'нет')}")
            result.append(f"публичных репозиториев: {data.get('public_repos', 0)}")
            result.append(f"публичных обсуждений (gists): {data.get('public_gists', 0)}")
            result.append(f"подписок (following): {data.get('following', 0)}")
            result.append(f"подписчиков (followers): {data.get('followers', 0)}")
            result.append("~" * 35)
            return "\n".join(result)
        elif response.status_code == 404:
            return f"пользователь '{username}' не найден"
        else:
            return f"ошибка {response.status_code}"

    except requests.exceptions.ConnectionError:
        return "нет подключения к интернету"
    except Exception as e:
        return f"ошибка {e}"


def get_user_repos_text(username):
    try:
        url = f"https://api.github.com/users/{username}/repos"
        params = {'sort': 'updated', 'per_page': 100, 'page': 1}
        response = requests.get(url, headers=HEADERS_GITHUB, params=params, timeout=10)

        if response.status_code == 200:
            repos = response.json()
            if not repos:
                return f"у пользователя '{username}' нет репозиториев"

            result = []
            result.append("\n" + "~" * 35 + f" РЕПОЗИТОРИИ ПОЛЬЗОВАТЕЛЯ {username} " + "~" * 35)

            for repo in repos:
                result.append(f"\nназвание: {repo['name']}")
                result.append(f"ссылка: {repo['html_url']}")
                result.append(f"просмотры: {repo['watchers_count']}")
                result.append(f"язык: {repo.get('language', 'не указан')}")
                result.append(f"видимость: {'публичный' if not repo['private'] else 'приватный'}")
                result.append(f"ветка по умолчанию: {repo['default_branch']}")
                result.append(f"кол-во звёзд: {repo['stargazers_count']}")
                result.append(f"кол-во копий: {repo['forks_count']}")
                result.append("~" * 35)

            return "\n".join(result)

        elif response.status_code == 404:
            return f"пользователь '{username}' не найден"
        else:
            return f"ошибка {response.status_code}"

    except requests.exceptions.ConnectionError:
        return "нет подключения к интернету"
    except Exception as e:
        return f"ошибка {e}"


def search_repositories_text(query):
    try:
        url = "https://api.github.com/search/repositories"

        params = {'q': query, 'sort': 'stars', 'order': 'desc', 'per_page': 10}
        response = requests.get(url, headers=HEADERS_GITHUB, params=params, timeout=10)

        if response.status_code == 200:
            data = response.json()

            result = []
            result.append(f"\nнайдено: {data['total_count']} репозиториев")

            if data['total_count'] == 0:
                result.append("ничего не найдено")
                return "\n".join(result)

            for i, repo in enumerate(data['items'][:10], 1):
                result.append("\n" + "~" * 35)
                result.append(f"{i}. {repo['name']}")
                result.append(f"владелец: {repo['owner']['login']}")
                result.append(f"ссылка: {repo['html_url']}")
                result.append(f"звёзды: {repo['stargazers_count']}")
                result.append(f"язык: {repo.get('language', 'не указан')}")
                result.append(f"описание: {repo.get('description', 'нет описания')[:100]}...")
                result.append("~" * 35)

            return "\n".join(result)

        elif response.status_code == 403 and 'rate limit' in response.text.lower():
            return "превышен лимит запросов к API"
        else:
            return f"ошибка {response.status_code}"

    except requests.exceptions.ConnectionError:
        return "нет подключения к интернету"
    except Exception as e:
        return f"ошибка {e}"


# интерфейс и запуск
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("программы")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        self.create_menu()

        self.main_frame = ttk.Frame(root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.title_label = ttk.Label(self.main_frame, text="выберите программу в меню выше", font=("Arial", 14))
        self.title_label.pack(pady=10)

        self.input_frame = ttk.Frame(self.main_frame)
        self.input_frame.pack(fill=tk.X, pady=5)

        self.input_label = ttk.Label(self.input_frame, text="")
        self.input_label.pack(side=tk.LEFT, padx=5)

        self.input_entry = ttk.Entry(self.input_frame, width=40)
        self.input_entry.pack(side=tk.LEFT, padx=5)
        self.input_entry.bind("<Return>", lambda e: self.execute_program())

        self.execute_btn = ttk.Button(self.input_frame, text="Выполнить", command=self.execute_program)
        self.execute_btn.pack(side=tk.LEFT, padx=5)

        self.output_text = scrolledtext.ScrolledText(self.main_frame, wrap=tk.WORD, width=80, height=25)
        self.output_text.pack(fill=tk.BOTH, expand=True, pady=10)

        self.input_frame.pack_forget()

    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        program_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="программы", menu=program_menu)
        program_menu.add_command(label="1. http-запросы", command=lambda: self.select_program(1))
        program_menu.add_command(label="2. системный монитор", command=lambda: self.select_program(2))
        program_menu.add_command(label="3. курсы валют", command=lambda: self.select_program(3))
        program_menu.add_command(label="4. GitHub API", command=lambda: self.select_program(4))
        program_menu.add_separator()
        program_menu.add_command(label="выход", command=self.root.quit)

    def select_program(self, program_num):
        self.current_program = program_num
        self.output_text.delete('1.0', tk.END)

        self.input_frame.pack(fill=tk.X, pady=5, before=self.output_text)

        if program_num == 1:
            self.title_label.config(text="проверка доступности сайтов")
            self.input_label.config(text="")
            self.input_entry.delete(0, tk.END)
            self.input_frame.pack_forget()
            self.execute_program()

        elif program_num == 2:
            self.title_label.config(text="системный монитор")
            self.input_label.config(text="")
            self.input_frame.pack_forget()
            self.execute_program()

        elif program_num == 3:
            self.title_label.config(text="курсы валют")
            self.input_label.config(text="код валюты (или 'все'):")
            self.input_entry.delete(0, tk.END)

        elif program_num == 4:
            self.title_label.config(text="GitHub API")
            self.input_label.config(text="введите юз (имя) пользователя или поисковый запрос:")
            self.input_entry.delete(0, tk.END)

    def execute_program(self):
        self.output_text.delete('1.0', tk.END)

        try:
            if self.current_program == 1:
                result = check_all_websites()
                self.output_text.insert(tk.END, result)

            elif self.current_program == 2:
                result = get_system_info()
                self.output_text.insert(tk.END, result)

            elif self.current_program == 3:
                user_input = self.input_entry.get().strip()
                if not user_input or user_input.lower() == 'все':
                    result = get_all_currencies_text()
                else:
                    result = find_currency_by_code_text(user_input)
                self.output_text.insert(tk.END, result)

            elif self.current_program == 4:
                user_input = self.input_entry.get().strip()
                if not user_input:
                    messagebox.showwarning("внимание!!", "введите данные")
                    return
                self.show_github_menu(user_input)

        except Exception as e:
            messagebox.showerror("ошибка", f"что-то пошло не так:\n{e}")

    def show_github_menu(self, user_input):
        dialog = tk.Toplevel(self.root)
        dialog.title("выберите действие")
        dialog.geometry("400x200")
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text=f"данные: {user_input}", font=("Arial", 10)).pack(pady=10)
        ttk.Label(dialog, text="что будем делать?").pack(pady=5)

        def github_action(action):
            dialog.destroy()
            if action == 1:
                result = get_user_profile_text(user_input)
            elif action == 2:
                result = get_user_repos_text(user_input)
            else:
                result = search_repositories_text(user_input)
            self.output_text.insert(tk.END, result)

        ttk.Button(dialog, text="просмотр профиля",
                   command=lambda: github_action(1)).pack(pady=5)
        ttk.Button(dialog, text="получить репозитории",
                   command=lambda: github_action(2)).pack(pady=5)
        ttk.Button(dialog, text="поиск репозиториев",
                   command=lambda: github_action(3)).pack(pady=5)


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()