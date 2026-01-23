# Module Structure Best Practices

## Standard Directory Layout

```
cloud_lms/
├── __init__.py                 # Package initialization
├── __manifest__.py             # Module metadata
├── models/                     # Business logic
│   ├── __init__.py
│   ├── course.py
│   ├── chapter.py
│   └── lesson.py
├── views/                      # UI definitions
│   ├── course_view.xml
│   ├── chapter_view.xml
│   └── menu.xml
├── security/                   # Access control
│   ├── security.xml
│   └── ir.model.access.csv
├── data/                       # Master data
│   └── sequence.xml
├── demo/                       # Demo data (optional)
│   └── demo_data.xml
├── controllers/                # HTTP controllers
│   ├── __init__.py
│   └── main.py
├── static/                     # Assets
│   ├── src/
│   │   ├── css/
│   │   ├── js/
│   │   └── xml/
│   └── description/
│       ├── icon.png
│       └── index.html
├── wizard/                     # Transient models
│   ├── __init__.py
│   └── enrollment_wizard.py
├── report/                     # Reports
│   ├── __init__.py
│   └── certificate_report.xml
└── tests/                      # Unit tests
    ├── __init__.py
    └── test_course.py
```

## File Naming Conventions

### Python Files

- `model_name.py` - Lowercase with underscores
- One model per file (recommended)
- Grouped related models allowed

### XML Files

- `model_name_view.xml` - Views
- `model_name_data.xml` - Data files
- `security.xml` - Security groups/rules
- `menu.xml` - Menu structure

### Model Names

- Technical name: `module.model` (e.g., `lms.course`)
- Python class: CamelCase (e.g., `LmsCourse`)

## Load Order in **manifest**.py

```python
'data': [
    # 1. Security (MUST be first)
    'security/security.xml',
    'security/ir.model.access.csv',

    # 2. Data files
    'data/sequence.xml',
    'data/categories.xml',

    # 3. Views
    'views/course_view.xml',
    'views/chapter_view.xml',
    'views/menu.xml',

    # 4. Reports
    'report/certificate_report.xml',

    # 5. Wizards
    'wizard/enrollment_wizard_view.xml',
],
'demo': [
    'demo/demo_data.xml',
],
```

## Model Organization

### Simple Module (< 5 models)

```
models/
├── __init__.py
└── models.py  # All models in one file
```

### Medium Module (5-10 models)

```
models/
├── __init__.py
├── course.py
├── chapter.py
└── lesson.py  # Related models together
```

### Large Module (> 10 models)

```
models/
├── __init__.py
├── course/
│   ├── course.py
│   ├── category.py
│   └── tag.py
├── content/
│   ├── chapter.py
│   └── lesson.py
└── assessment/
    ├── quiz.py
    └── question.py
```

---

**Best Practice**: Start simple, refactor as module grows
