# 🎓 Odoo Basics - Your Foundation

## What is Odoo?

**Odoo** is an open-source **Enterprise Resource Planning (ERP)** platform that provides integrated business applications for:

- Accounting
- CRM (Customer Relationship Management)
- Inventory
- Manufacturing
- **Website** (where our LMS will be accessible)
- And 40+ other modules

### Why Odoo for LMS?

✅ **Built-in features we need:**

- User management (students, instructors)
- Access control (who can see what)
- Portal (student interface)
- Messaging/chatter (discussions)
- Email notifications
- File storage
- Database (PostgreSQL)

✅ **Development advantages:**

- No need to build authentication system
- No need to build user interface from scratch
- No need to handle database connections
- Focus on LMS-specific features only!

---

## Odoo Architecture Overview

```
┌─────────────────────────────────────────┐
│         ODOO PLATFORM (Base)            │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐ │
│  │  base   │  │  mail   │  │  web    │ │ ← Core Modules
│  └─────────┘  └─────────┘  └─────────┘ │
└─────────────────┬───────────────────────┘
                  │
        ┌─────────┴─────────┐
        │                   │
┌───────▼────────┐  ┌───────▼────────┐
│  om_hospital   │  │  real_estate   │  ← Your Existing Modules
└────────────────┘  └────────────────┘
                  │
          ┌───────▼────────┐
          │   cloud_lms    │  ← What we're building
          └────────────────┘
```

Each module **extends** Odoo's functionality without modifying core code.

---

## Key Concepts You Must Understand

### 1. Module (Add-on)

A **module** is a folder with Python and XML files that adds features to Odoo.

**Example: Your workspace modules**

```
custom_addons/
├── om_hospital/      ← Hospital management module
├── real_estate_ads/  ← Real estate module
├── college_erp/      ← College management module
└── cloud_lms/        ← LMS module (what you're building)
```

Each folder is a **module**.

### 2. Model = Database Table

In Odoo, you don't write SQL. You create **Python classes** called **models**, and Odoo automatically creates database tables.

**Example:**

```python
# Python code (models/course.py)
class LmsCourse(models.Model):
    _name = 'lms.course'
    name = fields.Char(string='Title')
    price = fields.Float(string='Price')
```

**Result:** Odoo creates this table automatically:

```sql
-- PostgreSQL table (auto-created)
CREATE TABLE lms_course (
    id SERIAL PRIMARY KEY,
    name VARCHAR,
    price NUMERIC
);
```

**You never write SQL!** Odoo handles it.

### 3. ORM (Object-Relational Mapping)

ORM lets you work with database using Python objects instead of SQL queries.

**Without ORM (raw SQL):**

```sql
SELECT * FROM lms_course WHERE price > 100;
```

**With Odoo ORM (Python):**

```python
courses = self.env['lms.course'].search([('price', '>', 100)])
```

Much easier! And safer.

### 4. Views = User Interface

Views define how data appears on screen (forms, lists, cards).

**Example:**

```xml
<!-- Tree view = List of courses -->
<tree>
    <field name="name"/>
    <field name="price"/>
</tree>

<!-- Form view = Course detail page -->
<form>
    <sheet>
        <field name="name"/>
        <field name="price"/>
    </sheet>
</form>
```

Odoo renders these as beautiful web pages automatically!

### 5. The `self.env` Object

This is **the most important object** in Odoo. It gives you access to everything:

```python
# Access any model
courses = self.env['lms.course']

# Get current user
current_user = self.env.user

# Get current company
company = self.env.company

# Run as superuser (bypass security)
admin_courses = self.env['lms.course'].sudo()
```

Think of `self.env` as your **gateway to the entire Odoo system**.

---

## Odoo Request-Response Flow

When a user clicks something in Odoo:

```
1. USER CLICKS
   ↓
2. WEB CONTROLLER receives request
   ↓
3. MODEL METHOD is called (business logic)
   ↓
4. DATABASE QUERY via ORM
   ↓
5. RESULT RETURNED to model
   ↓
6. VIEW RENDERS the data
   ↓
7. USER SEES the result
```

**Example: Creating a course**

```
1. Instructor clicks "Create Course" button
   ↓
2. Browser sends POST to /web/dataset/call_kw/lms.course/create
   ↓
3. Odoo calls course.create({'name': 'Python 101', 'price': 49.99})
   ↓
4. ORM executes: INSERT INTO lms_course (name, price) VALUES (...)
   ↓
5. New course ID returned (e.g., 42)
   ↓
6. Form view renders course #42
   ↓
7. Instructor sees the new course form
```

All this happens automatically!

---

## Essential Odoo Patterns

### Pattern 1: Search Records

```python
# Find all courses
all_courses = self.env['lms.course'].search([])

# Find published courses
published = self.env['lms.course'].search([('state', '=', 'published')])

# Find courses over $50
expensive = self.env['lms.course'].search([('price', '>', 50)])

# Combine conditions (AND)
result = self.env['lms.course'].search([
    ('state', '=', 'published'),
    ('price', '>', 50)
])

# OR conditions
result = self.env['lms.course'].search([
    '|',  # OR operator
    ('price', '<', 10),
    ('price', '>', 100)
])
```

### Pattern 2: Create Records

```python
# Create a course
course = self.env['lms.course'].create({
    'name': 'Python for Beginners',
    'price': 49.99,
    'level': 'beginner'
})

print(course.id)  # e.g., 42
print(course.name)  # "Python for Beginners"
```

### Pattern 3: Update Records

```python
# Update single course
course.write({'price': 39.99})

# Update multiple courses
courses = self.env['lms.course'].search([('price', '>', 100)])
courses.write({'level': 'advanced'})
```

### Pattern 4: Delete Records

```python
# Delete a course
course.unlink()

# Delete multiple courses
courses = self.env['lms.course'].search([('state', '=', 'draft')])
courses.unlink()
```

### Pattern 5: Access Related Records

```python
# Get course's category
category = course.category_id

# Get course's chapters
chapters = course.chapter_ids

# Get all lessons in a course
lessons = course.chapter_ids.lesson_ids

# Chain relationships
instructor_name = course.instructor_id.name
```

---

## Odoo Field Types (Quick Reference)

| Python Code          | Database Type  | UI Widget       | Example             |
| -------------------- | -------------- | --------------- | ------------------- |
| `fields.Char()`      | VARCHAR        | Text input      | Name, Title         |
| `fields.Text()`      | TEXT           | Textarea        | Description         |
| `fields.Integer()`   | INTEGER        | Number input    | Age, Count          |
| `fields.Float()`     | NUMERIC        | Number input    | Price, Rating       |
| `fields.Boolean()`   | BOOLEAN        | Checkbox        | Active, Published   |
| `fields.Date()`      | DATE           | Date picker     | Birth Date          |
| `fields.Datetime()`  | TIMESTAMP      | DateTime picker | Created At          |
| `fields.Selection()` | VARCHAR        | Dropdown        | State, Level        |
| `fields.Many2one()`  | INTEGER (FK)   | Dropdown        | Category, User      |
| `fields.One2many()`  | - (Reverse)    | List            | Chapters, Lessons   |
| `fields.Many2many()` | Junction table | Tags            | Tags, Prerequisites |
| `fields.Binary()`    | BYTEA          | File upload     | Image, PDF          |

---

## The Manifest File Explained

Every module needs `__manifest__.py`:

```python
{
    'name': 'Module Name',           # Shows in Apps menu
    'version': '17.0.1.0.0',         # Odoo 17, version 1.0.0
    'category': 'Education',          # Category in Apps
    'depends': ['base', 'mail'],      # Required modules
    'data': [                         # Files to load (order matters!)
        'security/security.xml',      # 1. Groups first
        'security/ir.model.access.csv', # 2. Access rights
        'data/sequence.xml',          # 3. Data
        'views/menu.xml',             # 4. Menus
        'views/course_view.xml',      # 5. Views
    ],
    'installable': True,              # Can install
    'application': True,              # Shows as app (not just module)
}
```

**Loading Order is Critical!**

- Security files must load before views
- Menus must load before views that use them
- Data files before views that display the data

---

## Odoo Directory Structure Explained

```
cloud_lms/                    ← Module root
│
├── __init__.py              ← Imports models, controllers
│   Content: from . import models
│
├── __manifest__.py          ← Module metadata
│   Content: {name, version, depends, data, ...}
│
├── models/                  ← Python models (business logic)
│   ├── __init__.py         ← Imports all model files
│   ├── course.py           ← lms.course model
│   └── lesson.py           ← lms.lesson model
│
├── views/                   ← XML views (UI)
│   ├── menu.xml            ← Menu items
│   ├── course_view.xml     ← Course views (tree, form)
│   └── lesson_view.xml     ← Lesson views
│
├── security/                ← Access control
│   ├── security.xml        ← Groups, record rules
│   └── ir.model.access.csv ← Model access rights (CRUD)
│
├── data/                    ← Default data
│   ├── sequence.xml        ← Auto-numbering sequences
│   └── email_template.xml  ← Email templates
│
├── static/                  ← Frontend assets
│   ├── description/icon.png ← Module icon
│   ├── src/css/            ← Stylesheets
│   ├── src/js/             ← JavaScript
│   └── src/img/            ← Images
│
└── controllers/             ← Web routes (optional)
    └── main.py             ← HTTP controllers
```

---

## How Odoo Loads Your Module

### Step 1: Installation

When you click "Install" in Apps menu:

```
1. Odoo reads __manifest__.py
   ↓
2. Checks if 'depends' modules are installed
   ↓
3. Imports Python code from __init__.py
   ↓
4. Creates database tables from models
   ↓
5. Loads XML files from 'data' list (in order!)
   ↓
6. Marks module as "installed"
   ↓
7. Refreshes menu, views, security
```

### Step 2: Module Update

When you click "Upgrade":

```
1. Reloads Python code (new model changes)
   ↓
2. Updates database schema (new fields)
   ↓
3. Reloads XML files (new views)
   ↓
4. Updates security rules
   ↓
5. Module ready with new changes!
```

**Important:** Always "Upgrade" after code changes!

---

## Odoo Developer Mode

**Enable Developer Mode:**
Settings → (scroll down) → Activate the developer mode

**What it gives you:**

- View field technical names
- Access to Settings → Technical menu
- Edit views directly
- See model/field information
- Python shell access
- Better error messages

**Always develop with developer mode ON!**

---

## Common Odoo Decorators

### @api.depends()

```python
@api.depends('chapter_ids')
def _compute_chapter_count(self):
    for course in self:
        course.chapter_count = len(course.chapter_ids)
```

Tells Odoo: "Recompute when chapter_ids changes"

### @api.constrains()

```python
@api.constrains('price')
def _check_price(self):
    for course in self:
        if course.price < 0:
            raise ValidationError('Price cannot be negative!')
```

Validates field values before saving.

### @api.model

```python
@api.model
def create(self, vals):
    # Custom logic before create
    return super().create(vals)
```

Method works on the model class, not specific records.

### @api.onchange()

```python
@api.onchange('category_id')
def _onchange_category(self):
    # Auto-fill tags when category changes
    self.tag_ids = self.category_id.default_tag_ids
```

Triggered when field changes in UI (before saving).

---

## Debugging in Odoo

### Method 1: Python Shell

```python
# Settings → Technical → Python Code
course = env['lms.course'].search([('name', '=', 'Python 101')])
print(course.price)
print(course.chapter_ids)
```

### Method 2: Logging

```python
import logging
_logger = logging.getLogger(__name__)

class LmsCourse(models.Model):
    def action_publish(self):
        _logger.info('Publishing course: %s', self.name)
        _logger.warning('Course has no chapters!')
        _logger.error('Failed to publish!')
```

### Method 3: Breakpoints (VSCode)

```python
import pdb; pdb.set_trace()  # Program stops here
# Or use VSCode debugger with breakpoints
```

---

## Odoo Conventions (Very Important!)

### Naming Conventions

| Type         | Convention          | Example                |
| ------------ | ------------------- | ---------------------- |
| Model name   | `module.entity`     | `lms.course`           |
| Python class | PascalCase          | `LmsCourse`            |
| Python file  | snake_case          | `course.py`            |
| XML ID       | `module_model_type` | `lms_course_view_form` |
| Field name   | snake_case          | `instructor_id`        |
| Method name  | snake_case          | `action_publish`       |

### File Organization

**Models:** One file per model (not all in one file)

```
models/
├── course.py           ← lms.course
├── chapter.py          ← lms.chapter
└── lesson.py           ← lms.lesson
```

**Views:** One file per model or logical group

```
views/
├── course_view.xml     ← All course views
├── lesson_view.xml     ← All lesson views
└── menu.xml            ← All menus
```

---

## Your Existing Modules as Examples

### om_hospital Module

- **Good for learning:** Security, workflows, state management
- **Check:** `models/patient.py` for computed fields
- **Check:** `models/appointment.py` for state machine
- **Check:** `views/` for view examples

### real_estate_ads Module

- **Good for learning:** Many2many, offers system
- **Check:** `models/property.py` for relationships
- **Check:** `models/property_offer.py` for related records

### college_erp Module

- **Good for learning:** Student management (similar to LMS)
- **Check:** Structure and organization

**Study these before building LMS!**

---

## Quick Start Checklist

Before starting Phase 1:

- [ ] Odoo 17 server is running
- [ ] Can access http://localhost:8069
- [ ] Developer mode is enabled
- [ ] Studied one existing module (om_hospital recommended)
- [ ] Understand: Model, View, ORM, `self.env`
- [ ] PostgreSQL is installed and working
- [ ] VSCode is configured
- [ ] Read this entire document

---

## Next Steps

1. ✅ You've read Odoo basics
2. → Read: `.agent/architecture/overview.md` (system architecture)
3. → Study: Your existing modules (15 mins each)
4. → Start: `.agent/phases/phase-01-foundation.md`

---

## Key Takeaways

1. **Odoo = Framework + Database + UI**: You focus on business logic
2. **Model = Table**: Python class becomes database table
3. **ORM > SQL**: Never write raw SQL
4. **`self.env` = Everything**: Access to entire system
5. **Views = XML**: Define UI in XML files
6. **Manifest = Config**: Tells Odoo what to load
7. **Decorator = Trigger**: `@api.depends`, `@api.constrains`

---

**Understood these concepts?** → Move to [architecture/overview.md](../architecture/overview.md)

**Still confused?** → Study `om_hospital` module for 30 minutes, then re-read this.

---

_Remember: Odoo handles database, UI, security, users. You just add LMS logic!_ 🚀
