CATEGORY_MAPPING = {
    'problem': [
        'sanitation',
        'safety', 
        'road_safety',
        'greening',
        'equipment',
        'repair',
        'building_damage'
    ],
    'suggestion': [
        'suggestion'
    ],
    'complaint': [
        'noise',
        'complaint'
    ],
    'other': [
        'other',
        'other_main'
    ]
}

DEFAULT_SUB_CATEGORIES = {
    'problem': 'sanitation',
    'suggestion': 'suggestion',
    'complaint': 'complaint',
    'other': 'other'
}

REVERSE_MAPPING = {}
for main_category, sub_categories in CATEGORY_MAPPING.items():
    for sub_category in sub_categories:
        REVERSE_MAPPING[sub_category] = main_category

def get_main_category(sub_category_code):
    return REVERSE_MAPPING.get(sub_category_code, 'other')

def get_sub_categories(main_category):
    return CATEGORY_MAPPING.get(main_category, [])

def get_default_sub_category(main_category):
    sub_categories = get_sub_categories(main_category)
    if sub_categories and len(sub_categories) > 0:
        return sub_categories[0]
    return DEFAULT_SUB_CATEGORIES.get(main_category, 'other')