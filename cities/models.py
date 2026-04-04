from django.db import models


class City(models.Model):
    name = models.CharField(max_length=100)
    population = models.IntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name


class Indicator(models.Model):
    CATEGORY_CHOICES = [
        ('transport', 'Транспорт'),
        ('ecology', 'Экология'),
        ('housing', 'ЖКХ'),
        ('safety', 'Безопасность'),
    ]

    STATUS_CHOICES = [
        ('good', 'Норма'),
        ('warn', 'Внимание'),
        ('danger', 'Критично'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Низкий'),
        ('medium', 'Средний'),
        ('high', 'Высокий'),
    ]

    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name='indicators')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='ecology')
    name = models.CharField(max_length=100)
    value = models.FloatField()
    unit = models.CharField(max_length=50, blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='good')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='low')
    recommendation = models.TextField(blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.city.name})"


class Complaint(models.Model):
    CATEGORY_CHOICES = [
        ('ecology', 'Экология'),
        ('transport', 'Транспорт'),
        ('housing', 'ЖКХ'),
        ('safety', 'Безопасность'),
    ]

    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('work', 'В работе'),
        ('done', 'Решена'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='ecology')
    district = models.CharField(max_length=100, blank=True)
    address = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
