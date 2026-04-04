from django.conf import settings
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render

from .models import City, Complaint, Indicator

CATEGORY_META = [
    {'name': 'transport', 'display_name': 'Транспорт'},
    {'name': 'ecology', 'display_name': 'Экология'},
    {'name': 'housing', 'display_name': 'ЖКХ'},
    {'name': 'safety', 'display_name': 'Безопасность'},
]


def _display_category(slug):
    for c in CATEGORY_META:
        if c['name'] == slug:
            return c['display_name']
    return slug


def _ensure_demo_data():
    city, _ = City.objects.get_or_create(
        name='Алматы',
        defaults={
            'population': 2_000_000,
            'description': 'Город Алматы — пилотная площадка мониторинга.',
        },
    )
    if city.indicators.exists():
        return city

    seed = [
        ('ecology', 'Индекс качества воздуха AQI', 118, '', 'warn', 'high',
         'Усилить контроль выбросов в промзонах; информировать жителей.'),
        ('ecology', 'Шум в жилых кварталах', 68, 'дБ', 'good', 'low', ''),
        ('transport', 'Средняя скорость на магистралях', 32, 'км/ч', 'warn', 'medium',
         'Синхронизировать светофоры на проспектах с пиковой нагрузкой.'),
        ('transport', 'Загрузка общественного транспорта', 74, '%', 'good', 'low', ''),
        ('housing', 'Аварии на теплосетях (месяц)', 12, '', 'danger', 'high',
         'Приоритетный выезд бригад в районы с повторными обращениями.'),
        ('housing', 'Жалобы на ЖКХ (неделя)', 41, '', 'warn', 'medium', ''),
        ('safety', 'Преступность на 100 тыс. жит.', 18, '', 'good', 'low', ''),
        ('safety', 'Время прибытия экстренных служб', 9.2, 'мин', 'warn', 'medium',
         'Оптимизировать маршруты в часы пик.'),
    ]
    for cat, name, value, unit, status, priority, rec in seed:
        Indicator.objects.create(
            city=city,
            category=cat,
            name=name,
            value=value,
            unit=unit or None,
            status=status,
            priority=priority,
            recommendation=rec or None,
        )
    if not Complaint.objects.exists():
        Complaint.objects.create(
            title='Демо: запах в промзоне',
            description='Поступило тестовое обращение для проверки раздела.',
            category='ecology',
            district='Алмалинский',
            status='new',
        )
    return city


def _summary_for_indicators(indicators):
    items = list(indicators)
    if not items:
        return {
            'what': 'Пока нет показателей — добавьте данные в админке или дождитесь загрузки.',
            'critical': 'Недостаточно данных для оценки.',
            'action': 'Заполните индикаторы по направлениям и обновите страницу.',
        }
    danger = [i for i in items if i.status == 'danger']
    warn = [i for i in items if i.status == 'warn']
    if danger:
        names = ', '.join(i.name for i in danger[:3])
        return {
            'what': f'Зафиксированы критические отклонения: {names}.',
            'critical': 'Высокая: требуется оперативная реакция ответственных служб.',
            'action': 'Сфокусироваться на красных индикаторах, назначить ответственных и сроки.',
        }
    if warn:
        return {
            'what': 'Есть отклонения в пределах «внимание» — ситуация под контролем, но требует наблюдения.',
            'critical': 'Средняя: без срочных мер, но с риском эскалации.',
            'action': 'Запланировать профилактические меры и мониторинг динамики.',
        }
    return {
        'what': 'Ключевые показатели в пределах нормы.',
        'critical': 'Низкая: критических сигналов нет.',
        'action': 'Поддерживать текущий режим и продолжать плановый мониторинг.',
    }


def index(request):
    _ensure_demo_data()
    return render(
        request,
        'index.html',
        {
            'gemini_api_key': getattr(settings, 'GEMINI_API_KEY', '') or '',
            'tomtom_api_key': getattr(settings, 'TOMTOM_API_KEY', '') or '',
        },
    )


def category_view(request, category_name):
    city = _ensure_demo_data()
    valid = {c['name'] for c in CATEGORY_META}
    if category_name not in valid:
        messages.error(request, 'Неизвестная категория.')
        return redirect('index')
    indicators = city.indicators.filter(category=category_name)
    return render(
        request,
        'category.html',
        {
            'city': city,
            'category_name': _display_category(category_name),
            'category_slug': category_name,
            'indicators': indicators,
            'summary': _summary_for_indicators(indicators),
            'nav_active': 'dashboard',
        },
    )


def complaints_view(request):
    _ensure_demo_data()
    return render(request, 'cities/complaints.html', {'nav_active': 'complaints'})


def settings_view(request):
    _ensure_demo_data()
    return render(request, 'cities/settings.html', {'nav_active': 'settings'})


def entry_view(request):
    return render(request, 'cities/entry.html')


def complaint_create_view(request):
    _ensure_demo_data()
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'

    if request.method == 'POST':
        title = (request.POST.get('title') or '').strip()
        description = (request.POST.get('description') or '').strip()
        category = request.POST.get('category') or 'ecology'
        district = (request.POST.get('district') or '').strip()
        address = (request.POST.get('address') or '').strip()
        allowed = {c[0] for c in Complaint.CATEGORY_CHOICES}
        if category not in allowed:
            category = 'ecology'
        if not title or not description:
            if is_ajax:
                return JsonResponse({'ok': False, 'error': 'Заполните заголовок и описание.'}, status=400)
            messages.error(request, 'Заполните заголовок и описание.')
            return render(
                request,
                'cities/complaint.html',
                {
                    'nav_active': 'complaints',
                },
            )
        c = Complaint.objects.create(
            title=title[:200],
            description=description,
            category=category,
            district=district[:100],
            address=address[:255],
            status='new',
        )
        if is_ajax:
            return JsonResponse({'ok': True, 'ticket': f'ALM-{c.pk:06d}'})
        messages.success(request, 'Обращение принято.')
        return redirect('complaints')
    return render(request, 'cities/complaint.html', {'nav_active': 'complaints'})
