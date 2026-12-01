from django.db import migrations


def seed_default_cards(apps, schema_editor):
    CopingCard = apps.get_model('coping', 'CopingCard')
    default_cards = [
        {
            'title': 'Progress Over Perfection',
            'category': 'Reframing',
            'card_text': 'My audience wants to learn from my ideas, not judge every pause. A natural pace makes my message clearer and more human.',
            'is_custom': False,
        },
        {
            'title': 'Nerves Mean I Care',
            'category': 'Reframing',
            'card_text': 'Adrenaline is my body preparing me to focus and perform. I can channel this energy into clear, steady speaking.',
            'is_custom': False,
        },
        {
            'title': 'Feet on the Floor',
            'category': 'Grounding',
            'card_text': 'Feel both feet planted firmly on the floor, drop your shoulders away from your ears, and take one slow exhale before speaking.',
            'is_custom': False,
        },
        {
            'title': 'Anchor to One Friendly Face',
            'category': 'Grounding',
            'card_text': 'When the room feels overwhelming, look at one attentive listener or focus on the top of your slide deck for three calm breaths.',
            'is_custom': False,
        },
        {
            'title': 'I Know My Material',
            'category': 'Confidence',
            'card_text': 'I prepared and rehearsed this topic. Even if I skip a detail, I know more about my work than anyone else in the room.',
            'is_custom': False,
        },
        {
            'title': 'Pauses Are Powerful',
            'category': 'Confidence',
            'card_text': 'Taking two seconds to breathe and glance at my notes shows composure and gives my listeners time to absorb key points.',
            'is_custom': False,
        },
    ]
    for item in default_cards:
        CopingCard.objects.get_or_create(
            title=item['title'],
            is_custom=False,
            defaults=item
        )


def unseed_default_cards(apps, schema_editor):
    CopingCard = apps.get_model('coping', 'CopingCard')
    CopingCard.objects.filter(is_custom=False, created_by__isnull=True).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('coping', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_default_cards, unseed_default_cards),
    ]