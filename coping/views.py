from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from accounts.models import CustomUser
from .forms import AdminDefaultCardForm, StudentCustomCardForm
from .models import CopingCard, UserFavoriteCard

MAX_FAVORITE_CARDS = 20


def _get_accessible_cards(user):
    """
    Returns default system cards plus custom cards owned by the current user.
    Students never see another student's private custom cards.
    """
    if user.role == CustomUser.Role.STUDENT:
        return CopingCard.objects.filter(
            Q(is_custom=False) | Q(is_custom=True, created_by=user)
        )
    return CopingCard.objects.filter(is_custom=False)


def _can_modify_card(user, card):
    """
    Enforces BR-13:
    - Students can only edit/delete their own custom cards.
    - Wellness Admins can only edit/delete default system cards.
    - Teachers have read-only access.
    """
    if user.role == CustomUser.Role.STUDENT:
        return card.is_custom and card.created_by == user
    if user.role == CustomUser.Role.ADMIN:
        return not card.is_custom
    return False


@login_required
def card_list_view(request):
    cards = _get_accessible_cards(request.user)

    selected_category = request.GET.get('category', 'all')
    search_query = request.GET.get('q', '').strip()

    favorite_ids = set()
    favorite_count = 0
    if request.user.role == CustomUser.Role.STUDENT:
        favorite_ids = set(
            UserFavoriteCard.objects.filter(user=request.user).values_list('card_id', flat=True)
        )
        favorite_count = len(favorite_ids)

    if selected_category == 'favorites' and request.user.role == CustomUser.Role.STUDENT:
        cards = cards.filter(id__in=favorite_ids)
    elif selected_category in [c[0] for c in CopingCard.Category.choices]:
        cards = cards.filter(category=selected_category)

    if search_query:
        cards = cards.filter(
            Q(title__icontains=search_query) | Q(card_text__icontains=search_query)
        )

    context = {
        'cards': cards,
        'selected_category': selected_category,
        'search_query': search_query,
        'favorite_ids': favorite_ids,
        'favorite_count': favorite_count,
        'max_favorites': MAX_FAVORITE_CARDS,
        'categories': CopingCard.Category.choices,
    }
    return render(request, 'coping/card_list.html', context)


@login_required
def card_detail_view(request, pk):
    card = get_object_or_404(_get_accessible_cards(request.user), pk=pk)
    is_favorited = False
    if request.user.role == CustomUser.Role.STUDENT:
        is_favorited = UserFavoriteCard.objects.filter(user=request.user, card=card).exists()

    context = {
        'card': card,
        'is_favorited': is_favorited,
        'can_modify': _can_modify_card(request.user, card),
    }
    return render(request, 'coping/card_detail.html', context)


@login_required
def card_create_view(request):
    if request.user.role == CustomUser.Role.TEACHER:
        return render(request, 'accounts/403.html', status=403)

    is_student = request.user.role == CustomUser.Role.STUDENT
    FormClass = StudentCustomCardForm if is_student else AdminDefaultCardForm

    if request.method == 'POST':
        form = FormClass(request.POST)
        if form.is_valid():
            card = form.save(commit=False)
            card.created_by = request.user
            if is_student:
                card.is_custom = True
                card.category = CopingCard.Category.CUSTOM
            else:
                card.is_custom = False
            card.save()
            messages.success(request, f'Coping card "{card.title}" has been created.')
            return redirect('card_list')
        else:
            messages.error(request, "Please fix the validation errors below.")
    else:
        form = FormClass()

    context = {
        'form': form,
        'form_title': 'Create Custom Self-Talk Card' if is_student else 'Create Default Coping Card',
        'submit_label': 'Save Coping Card',
    }
    return render(request, 'coping/card_form.html', context)


@login_required
def card_update_view(request, pk):
    card = get_object_or_404(CopingCard, pk=pk)
    if not _can_modify_card(request.user, card):
        return render(request, 'accounts/403.html', status=403)

    FormClass = StudentCustomCardForm if card.is_custom else AdminDefaultCardForm

    if request.method == 'POST':
        form = FormClass(request.POST, instance=card)
        if form.is_valid():
            form.save()
            messages.success(request, f'Coping card "{card.title}" has been updated.')
            return redirect('card_detail', pk=card.pk)
        else:
            messages.error(request, "Please fix the validation errors below.")
    else:
        form = FormClass(instance=card)

    context = {
        'form': form,
        'card': card,
        'form_title': f'Edit Coping Card: {card.title}',
        'submit_label': 'Update Coping Card',
    }
    return render(request, 'coping/card_form.html', context)


@login_required
def card_delete_view(request, pk):
    card = get_object_or_404(CopingCard, pk=pk)
    if not _can_modify_card(request.user, card):
        return render(request, 'accounts/403.html', status=403)

    if request.method == 'POST':
        title = card.title
        card.delete()
        messages.success(request, f'Coping card "{title}" has been deleted.')
        return redirect('card_list')

    return render(request, 'coping/card_confirm_delete.html', {'card': card})


@login_required
def toggle_favorite_view(request, pk):
    if request.user.role != CustomUser.Role.STUDENT:
        return render(request, 'accounts/403.html', status=403)

    if request.method == 'POST':
        card = get_object_or_404(_get_accessible_cards(request.user), pk=pk)
        existing = UserFavoriteCard.objects.filter(user=request.user, card=card).first()

        if existing:
            existing.delete()
            messages.info(request, f'Removed "{card.title}" from your Favorites.')
        else:
            current_count = UserFavoriteCard.objects.filter(user=request.user).count()
            if current_count >= MAX_FAVORITE_CARDS:
                messages.error(
                    request,
                    f"Maximum limit reached: You can bookmark up to {MAX_FAVORITE_CARDS} favorite coping cards."
                )
            else:
                UserFavoriteCard.objects.create(user=request.user, card=card)
                messages.success(request, f'Added "{card.title}" to your Favorites!')

    next_url = request.POST.get('next') or 'card_list'
    if next_url == 'card_detail':
        return redirect('card_detail', pk=pk)
    return redirect('card_list')