from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import role_required
from accounts.models import CustomUser
from .forms import PresentationCoachForm
from .models import PresentationReview
from .services import analyze_presentation_content, extract_pptx_text


@login_required
@role_required(CustomUser.Role.STUDENT)
def coach_dashboard_view(request):
    if request.method == 'POST':
        form = PresentationCoachForm(request.POST, request.FILES)
        if form.is_valid():
            title = form.cleaned_data['title'].strip()
            pptx_file = form.cleaned_data.get('pptx_file')
            script_text = (form.cleaned_data.get('script_text') or '').strip()

            try:
                if pptx_file:
                    source_type = PresentationReview.SourceType.PPTX
                    extracted_text = extract_pptx_text(pptx_file)
                else:
                    source_type = PresentationReview.SourceType.SCRIPT
                    extracted_text = script_text

                if not extracted_text.strip():
                    messages.error(request, "No readable slide text was found in the uploaded file.")
                    reviews = PresentationReview.objects.select_related('user').filter(user=request.user)
                    return render(request, 'ai_coach/dashboard.html', {'form': form, 'reviews': reviews})

                feedback = analyze_presentation_content(extracted_text)
                qa_list = [
                    {
                        'question': qa.question,
                        'suggested_answer': qa.suggested_answer,
                    }
                    for qa in feedback.qa_pairs
                ]

                with transaction.atomic():
                    review = PresentationReview.objects.create(
                        user=request.user,
                        title=title,
                        source_type=source_type,
                        extracted_text=extracted_text,
                        overall_summary=feedback.overall_summary,
                        strengths=list(feedback.strengths),
                        improvements=list(feedback.improvements),
                        qa_pairs=qa_list,
                    )

                messages.success(request, f'AI feedback and Q&A prep generated for "{review.title}"!')
                return redirect('coach_review_detail', pk=review.pk)

            except Exception as exc:
                messages.error(
                    request,
                    f"Unable to generate AI feedback right now ({exc}). Please verify your file or API key and try again."
                )
        else:
            messages.error(request, "Please fix the validation errors highlighted below.")
    else:
        form = PresentationCoachForm()

    reviews = PresentationReview.objects.select_related('user').filter(user=request.user)
    return render(request, 'ai_coach/dashboard.html', {'form': form, 'reviews': reviews})


@login_required
@role_required(CustomUser.Role.STUDENT)
def coach_review_detail_view(request, pk):
    review = get_object_or_404(PresentationReview, pk=pk, user=request.user)
    return render(request, 'ai_coach/review_detail.html', {'review': review})


@login_required
@role_required(CustomUser.Role.STUDENT)
@require_POST
def coach_review_delete_view(request, pk):
    review = get_object_or_404(PresentationReview, pk=pk, user=request.user)
    with transaction.atomic():
        title = review.title
        review.delete()
    messages.info(request, f'Deleted AI review "{title}".')
    return redirect('ai_coach_dashboard')