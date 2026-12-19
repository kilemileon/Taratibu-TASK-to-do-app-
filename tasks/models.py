from django.contrib.auth.models import User
from django.db import models


class TodoList(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lists')
    name = models.CharField(max_length=120)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def open_count(self):
        if hasattr(self, 'open_tasks'):
            return self.open_tasks
        prefetched = getattr(self, '_prefetched_objects_cache', {})
        if 'items' in prefetched:
            return sum(1 for item in prefetched['items'] if not item.is_done)
        return self.items.filter(is_done=False).count()

    def __str__(self):
        return self.name


class TodoItem(models.Model):
    todo_list = models.ForeignKey(TodoList, on_delete=models.CASCADE, related_name='items')
    text = models.CharField(max_length=255)
    is_done = models.BooleanField(default=False)
    due_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['is_done', 'due_date', 'created_at']
        indexes = [
            models.Index(fields=['todo_list', 'is_done', 'created_at']),
        ]

    def __str__(self):
        return self.text
