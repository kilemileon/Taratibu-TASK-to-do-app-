from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Prefetch, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from datetime import date
from django.utils import timezone
from django.utils.dateparse import parse_date
from django.contrib import messages
from django.shortcuts import redirect, render

from .forms import SignUpForm
from .models import TodoItem, TodoList



def signup_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account registered successfully. Please sign in.")
            return redirect('login')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})
@login_required
def dashboard(request):
    lists = (
        TodoList.objects.filter(owner=request.user)
        .annotate(open_tasks=Count('items', filter=Q(items__is_done=False)))
        .order_by('-created_at')
    )
    return render(request, 'tasks/dashboard.html', {'lists': lists})


@login_required
@require_POST
def create_list(request):
    name = request.POST.get('name', '').strip()
    if name:
        new_list = TodoList.objects.create(owner=request.user, name=name)
        return redirect('list_detail', list_id=new_list.id)
    return redirect('dashboard')


@login_required
def list_detail(request, list_id):
    todo_list = get_object_or_404(
        TodoList.objects.prefetch_related(
            Prefetch('items', queryset=TodoItem.objects.order_by('is_done', 'due_date', 'created_at'))
        ),
        id=list_id,
        owner=request.user,
    )

    status_filter = request.GET.get('filter', 'all').lower()
    if status_filter not in {'all', 'open', 'done'}:
        status_filter = 'all'

    all_items = list(todo_list.items.all())
    if status_filter == 'open':
        items = [item for item in all_items if not item.is_done]
    elif status_filter == 'done':
        items = [item for item in all_items if item.is_done]
    else:
        items = all_items

    today = timezone.localdate()
    overdue_ids = {
        item.id
        for item in all_items
        if item.due_date and not item.is_done and item.due_date < today
    }

    edit_item_id = request.GET.get('edit')
    return render(request, 'tasks/list_detail.html', {
        'todo_list': todo_list,
        'items': items,
        'status_filter': status_filter,
        'has_completed': any(item.is_done for item in all_items),
        'today': today,
        'overdue_ids': overdue_ids,
        'edit_item_id': int(edit_item_id) if edit_item_id and edit_item_id.isdigit() else None,
    })


@login_required
@require_POST
def rename_list(request, list_id):
    todo_list = get_object_or_404(TodoList.objects.only('id', 'name'), id=list_id, owner=request.user)
    name = request.POST.get('name', '').strip()
    if name:
        todo_list.name = name
        todo_list.save(update_fields=['name'])
    return redirect('list_detail', list_id=todo_list.id)


@login_required
@require_POST
def delete_list(request, list_id):
    todo_list = get_object_or_404(TodoList.objects.only('id'), id=list_id, owner=request.user)
    todo_list.delete()
    return redirect('dashboard')


@login_required
@require_POST
def add_item(request, list_id):
    todo_list = get_object_or_404(TodoList.objects.only('id'), id=list_id, owner=request.user)
    text = request.POST.get('text', '').strip()
    if text:
        TodoItem.objects.create(todo_list=todo_list, text=text)
    return redirect('list_detail', list_id=todo_list.id)


@login_required
@require_POST
def toggle_item(request, item_id):
    item = get_object_or_404(
        TodoItem.objects.select_related('todo_list').only('id', 'is_done', 'todo_list_id'),
        id=item_id,
        todo_list__owner=request.user,
    )
    item.is_done = not item.is_done
    item.save(update_fields=['is_done'])
    return redirect('list_detail', list_id=item.todo_list_id)


@login_required
@require_POST
def edit_item(request, item_id):
    item = get_object_or_404(
        TodoItem.objects.select_related('todo_list').only('id', 'text', 'due_date', 'todo_list_id'),
        id=item_id,
        todo_list__owner=request.user,
    )
    text = request.POST.get('text', '').strip()
    raw_due_date = request.POST.get('due_date', '').strip()
    if text:
        item.text = text
        item.due_date = parse_date(raw_due_date) if raw_due_date else None
        item.save(update_fields=['text', 'due_date'])
    return redirect('list_detail', list_id=item.todo_list_id)


@login_required
@require_POST
def delete_item(request, item_id):
    item = get_object_or_404(
        TodoItem.objects.select_related('todo_list').only('id', 'todo_list_id'),
        id=item_id,
        todo_list__owner=request.user,
    )
    list_id = item.todo_list_id
    item.delete()
    return redirect('list_detail', list_id=list_id)

@login_required
def list_detail(request, list_id):
    todo_list = get_object_or_404(
        TodoList.objects.prefetch_related(
            Prefetch('items', queryset=TodoItem.objects.order_by('is_done', 'due_date', 'created_at'))
        ),
        id=list_id,
        owner=request.user,
    )

    status_filter = request.GET.get('filter', 'all').lower()
    if status_filter not in {'all', 'open', 'done'}:
        status_filter = 'all'

    all_items = list(todo_list.items.all())
    if status_filter == 'open':
        items = [item for item in all_items if not item.is_done]
    elif status_filter == 'done':
        items = [item for item in all_items if item.is_done]
    else:
        items = all_items

    today = timezone.localdate()
    overdue_ids = {
        item.id
        for item in all_items
        if item.due_date and not item.is_done and item.due_date < today
    }

    edit_item_id = request.GET.get('edit')
    return render(request, 'tasks/list_detail.html', {
        'todo_list': todo_list,
        'items': items,
        'status_filter': status_filter,
        'has_completed': any(item.is_done for item in all_items),
        'today': today,
        'overdue_ids': overdue_ids,
        'edit_item_id': int(edit_item_id) if edit_item_id and edit_item_id.isdigit() else None,
    })


@login_required
@require_POST
def add_item(request, list_id):
    todo_list = get_object_or_404(TodoList.objects.only('id'), id=list_id, owner=request.user)
    text = request.POST.get('text', '').strip()
    raw_due_date = request.POST.get('due_date', '').strip()
    due_date = parse_date(raw_due_date) if raw_due_date else None

    if text:
        TodoItem.objects.create(todo_list=todo_list, text=text, due_date=due_date)
    return redirect('list_detail', list_id=todo_list.id)


@login_required
@require_POST
def clear_completed(request, list_id):
    todo_list = get_object_or_404(TodoList.objects.only('id'), id=list_id, owner=request.user)
    TodoItem.objects.filter(todo_list=todo_list, is_done=True).delete()

    status_filter = request.POST.get('filter', 'all').lower()
    if status_filter in {'all', 'open', 'done'}:
        return redirect(f"/lists/{todo_list.id}/?filter={status_filter}")
    return redirect('list_detail', list_id=todo_list.id)

