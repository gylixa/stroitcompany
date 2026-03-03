# site_1/views.py
from django.shortcuts import render, redirect
import os
from django.conf import settings
from .models import Project
from django.contrib.auth import authenticate, login as auth_login, logout as auth_logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from .forms import FeedbackForm
from .models import Feedback

def index_page(request):
    projects = [
        {
            'name': 'Солнечный Город',
            'image': 'images/1.png',  
            'address': {'Город': 'Москва', 'Улица': 'Солнечная', 'Дом': '15'},
            'characteristics': ['Экологичный', 'Современный', 'Семейный'],
            'type': 'Жилой комплекс',
        },
        {
            'name': 'Небесная Гавань',
            'image': 'images/2.png',
            'address': {'Город': 'Санкт-Петербург', 'Улица': 'Набережная', 'Дом': '22'},
            'characteristics': ['Роскошный', 'Вид на море', 'Инновационный'],
            'type': 'Апартаменты',
        },
        {
            'name': 'Тихий Лес',
            'image': 'images/3.png',
            'address': {'Город': 'Казань', 'Улица': 'Лесная', 'Дом': '7'},
            'characteristics': ['Уютный', 'Природный', 'Спокойный'],
            'type': 'Коттеджный поселок',
        },
    ]
    return render(request, 'index.html', {'projects': projects})

def home_page(request):
    projects = [
        {'name': 'Проект дома А52', 'area': 52.02, 'price': 'от 2 900 000'},
        {'name': 'Проект дома Б102', 'area': 101.41, 'price': 'от 5 610 000'},
        {'name': 'Проект В200', 'area': 200.8, 'price': 'от 11 000 000'},
    ]
    return render(request, 'home.html', {'projects': projects})

def read_file_page(request):
    filename = ''
    content = ''
    error = ''

    if request.method == 'POST':
        filename = request.POST.get('filename', '').strip()

        if not filename:
            error = 'Имя файла не может быть пустым.'
        else:
            # Ограничиваем чтение только определённой папкой, например — media или files
            # Создайте папку `files` в корне проекта: test_1/files/
            file_path = os.path.join(settings.BASE_DIR, 'files', filename)

            # Защита от path traversal (.., /, \ и т.д.)
            if '..' in filename or filename.startswith('/') or filename.startswith('\\'):
                error = 'Недопустимое имя файла.'
            elif not os.path.isfile(file_path):
                error = f'Файл "{filename}" не найден в папке "files".'
            else:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                except UnicodeDecodeError:
                    error = 'Ошибка: файл не является текстовым (неподдерживаемая кодировка).'
                except Exception as e:
                    error = f'Ошибка при чтении файла: {e}'

    return render(request, 'read_file.html', {
        'filename': filename,
        'content': content,
        'error': error
    })

def projects_list(request):
    projects = Project.objects.prefetch_related(
        'buildings',
        'buildings__materials'
    ).all()
    return render(request, 'projects_list.html', {'projects': projects})

def login_view(request):
    context = {"page_name": "Страница авторизации"}
    
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        
        if form.is_valid():
            username = form.cleaned_data.get("username")
            password = form.cleaned_data.get("password")
            
            user = authenticate(username=username, password=password)
            
            if user is not None:
                auth_login(request, user)
                return redirect('/')
    else:
        form = AuthenticationForm()
    
    context["form"] = form
    
    return render(request, "registration/login.html", context)


def registration_page(request):
    context = {"page_name": "Страница регистрации"}

    if request.method == "POST":
        reg_form = UserCreationForm(request.POST)
        
        if reg_form.is_valid():
            # Сохраняем пользователя
            user = reg_form.save()
            
            # Получаем данные
            username = reg_form.cleaned_data.get("username")
            password = reg_form.cleaned_data.get("password1")
        
            # Аутентифицируем пользователя
            user = authenticate(username=username, password=password)
            
            if user is not None:
                # Входим в систему
                auth_login(request, user)
                messages.success(request, f'Регистрация успешна! Добро пожаловать, {username}!')
                return redirect('/')
            else:
                messages.error(request, 'Ошибка при входе после регистрации.')
        else:
            # Выводим ошибки валидации
            for field, errors in reg_form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        reg_form = UserCreationForm() 
            
    context["reg_form"] = reg_form    

    return render(request, "registration/registration_page.html", context)

def logout_view(request):
    auth_logout(request)
    return redirect('login')

def feedback_view(request):
    context = {"page_name": "Обратная связь"}
    
    if request.method == "POST":
        form = FeedbackForm(request.POST)
        
        if form.is_valid():
            form.save()
            return redirect('feedback')  # Перенаправляем на ту же страницу для очистки формы
    else:
        form = FeedbackForm()
    
    context['form'] = form
    context['data_items'] = Feedback.objects.all().order_by('-id')[:10]  # Последние 10 сообщений
    
    return render(request, "feedback.html", context)