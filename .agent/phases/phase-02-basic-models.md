# Phase 2: Basic Models - Course & Category

**Duration**: 3 days  
**Complexity**: ⭐⭐ Intermediate  
**Prerequisites**: Phase 1 completed

---

## 🎯 Learning Objectives

By the end of this phase, you will:

- ✅ Create Odoo models (Python classes that become database tables)
- ✅ Understand field types and their usage
- ✅ Implement model relationships (Many2one, One2many, Many2many)
- ✅ Use computed fields for automatic calculations
- ✅ Add model constraints and validations
- ✅ Inherit mail.thread for chatter functionality
- ✅ Create basic tree and form views

---

## 📚 Concepts to Learn

### 1. What is an Odoo Model?

An Odoo model is a **Python class** that represents a database table. When you create a model:

- Odoo automatically creates a PostgreSQL table
- Each field becomes a table column
- Odoo handles all SQL operations (no raw SQL needed!)

**Example**:

```python
class Course(models.Model):
    _name = 'lms.course'  # Database table name: lms_course

    name = fields.Char(string='Title')  # Column: name (varchar)
    price = fields.Float(string='Price')  # Column: price (numeric)
```

### 2. Odoo ORM (Object-Relational Mapping)

ORM lets you interact with database using Python objects instead of SQL:

```python
# Instead of SQL: SELECT * FROM lms_course WHERE price > 100
courses = self.env['lms.course'].search([('price', '>', 100)])

# Instead of SQL: INSERT INTO lms_course (name, price) VALUES ('Python', 49.99)
course = self.env['lms.course'].create({'name': 'Python', 'price': 49.99})
```

### 3. Field Types

Refer to `schemas/field-reference.md` for complete details. Most used:

- **Char** - Short text (name, code)
- **Text** - Long text (description)
- **Html** - Rich text editor
- **Integer** - Whole numbers
- **Float** - Decimals
- **Boolean** - True/False
- **Date/Datetime** - Dates
- **Selection** - Dropdown
- **Many2one** - Link to one record
- **One2many** - Link to many records (reverse)
- **Many2many** - Link many to many

---

## 🛠️ Step-by-Step Implementation

### Step 1: Create Course Category Model

Categories organize courses (e.g., Programming, Design, Business).

**File**: `cloud_lms/models/course_category.py`

```python
# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api
from odoo.exceptions import ValidationError


class LmsCourseCategory(models.Model):
    """
    Course categories for organizing courses into subjects/topics.
    Supports hierarchical structure (parent-child categories).
    """
    _name = 'lms.course.category'
    _description = 'LMS Course Category'
    _order = 'sequence, name'  # Default sorting
    _parent_name = 'parent_id'  # For hierarchy
    _parent_store = True  # Optimizes hierarchical queries

    # Basic Information
    name = fields.Char(
        string='Category Name',
        required=True,
        translate=True,  # Multi-language support
        help='Category display name (e.g., Programming, Business)'
    )

    code = fields.Char(
        string='Category Code',
        size=20,
        help='Short code for category (e.g., PROG, BUS)'
    )

    description = fields.Text(
        string='Description',
        translate=True,
        help='Detailed category description'
    )

    # Hierarchy (Parent-Child Structure)
    parent_id = fields.Many2one(
        'lms.course.category',
        string='Parent Category',
        ondelete='restrict',  # Cannot delete if has children
        index=True,
        help='Parent category for creating hierarchy'
    )

    parent_path = fields.Char(
        index=True,
        help='Internal field for hierarchy optimization'
    )

    child_ids = fields.One2many(
        'lms.course.category',
        'parent_id',
        string='Subcategories',
        help='Child categories under this category'
    )

    # Relationships
    course_ids = fields.One2many(
        'lms.course',
        'category_id',
        string='Courses',
        help='All courses in this category'
    )

    # Computed Fields
    course_count = fields.Integer(
        string='Number of Courses',
        compute='_compute_course_count',
        store=True,
        help='Total courses in this category'
    )

    # UI Customization
    icon = fields.Char(
        string='Icon Class',
        default='fa-folder',
        help='FontAwesome icon class (e.g., fa-laptop, fa-book)'
    )

    color = fields.Integer(
        string='Color Index',
        default=0,
        help='Color for UI display (0-11)'
    )

    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Display order (lower = higher priority)'
    )

    active = fields.Boolean(
        string='Active',
        default=True,
        help='Uncheck to archive category'
    )

    # Computed Methods
    @api.depends('course_ids')
    def _compute_course_count(self):
        """Calculate number of courses in category."""
        for category in self:
            category.course_count = len(category.course_ids)

    # Constraints
    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Category name must be unique!'),
        ('code_unique', 'unique(code)', 'Category code must be unique!'),
    ]

    @api.constrains('parent_id')
    def _check_parent_recursion(self):
        """Prevent circular parent-child relationships."""
        if not self._check_recursion():
            raise ValidationError('Error! You cannot create recursive categories.')

    # Display Name
    def name_get(self):
        """
        Customize how category name appears in dropdowns/forms.
        Shows full path for subcategories.
        """
        result = []
        for category in self:
            if category.parent_id:
                name = f"{category.parent_id.name} / {category.name}"
            else:
                name = category.name
            result.append((category.id, name))
        return result
```

**Key Learning Points**:

1. **Model Attributes** (`_name`, `_description`, etc.):
   - `_name` - Technical name (becomes table name)
   - `_description` - Human-readable description
   - `_order` - Default sorting
   - `_parent_store` - Hierarchy optimization

2. **Field Parameters**:
   - `required` - Must have value
   - `translate` - Multi-language support
   - `help` - Tooltip text
   - `index` - Database index for faster searches
   - `ondelete` - What happens when linked record deleted

3. **Computed Fields**:
   - Use `@api.depends()` decorator
   - Specify which fields trigger recomputation
   - Method name starts with `_compute_`

4. **Constraints**:
   - `_sql_constraints` - Database-level constraints
   - `@api.constrains()` - Python validation

### Step 2: Create Course Model

The main model for courses.

**File**: `cloud_lms/models/course.py`

```python
# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LmsCourse(models.Model):
    """
    Main course model representing individual courses in the LMS.
    Inherits mail.thread for chatter/messaging functionality.
    """
    _name = 'lms.course'
    _description = 'LMS Course'
    _inherit = ['mail.thread', 'mail.activity.mixin']  # Messaging features
    _order = 'sequence, name'

    # ========== BASIC INFORMATION ==========
    name = fields.Char(
        string='Course Title',
        required=True,
        tracking=True,  # Track changes in chatter
        translate=True,
        help='Main course title visible to students'
    )

    code = fields.Char(
        string='Course Code',
        required=True,
        copy=False,  # Don't copy when duplicating
        readonly=True,
        default='New',
        help='Unique course identifier (auto-generated)'
    )

    short_description = fields.Text(
        string='Short Description',
        tracking=True,
        help='Brief summary (max 500 chars) for course listings'
    )

    description = fields.Html(
        string='Full Description',
        sanitize=True,  # Remove dangerous HTML
        help='Detailed course description with formatting'
    )

    # ========== CATEGORIZATION ==========
    category_id = fields.Many2one(
        'lms.course.category',
        string='Category',
        required=True,
        ondelete='restrict',
        tracking=True,
        help='Course category/subject'
    )

    tag_ids = fields.Many2many(
        'lms.course.tag',
        'lms_course_tag_rel',  # Relation table
        'course_id',
        'tag_id',
        string='Tags',
        help='Keywords for filtering (e.g., Python, Beginner, Web Development)'
    )

    # ========== INSTRUCTOR ==========
    instructor_id = fields.Many2one(
        'res.users',
        string='Instructor',
        required=True,
        tracking=True,
        default=lambda self: self.env.user,  # Current user
        domain=[('share', '=', False)],  # Only internal users
        help='Course instructor/teacher'
    )

    instructor_name = fields.Char(
        string='Instructor Name',
        related='instructor_id.name',
        store=True,
        readonly=True
    )

    # ========== COURSE SETTINGS ==========
    level = fields.Selection([
        ('beginner', 'Beginner'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert')
    ], string='Difficulty Level', default='beginner', required=True, tracking=True)

    language = fields.Selection([
        ('en_US', 'English'),
        ('es_ES', 'Spanish'),
        ('fr_FR', 'French'),
        ('de_DE', 'German'),
        ('zh_CN', 'Chinese'),
    ], string='Language', default='en_US', required=True)

    duration_hours = fields.Float(
        string='Duration (Hours)',
        digits=(5, 2),  # Max 999.99
        help='Estimated completion time'
    )

    # ========== STATE & PUBLISHING ==========
    state = fields.Selection([
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived')
    ], string='Status', default='draft', required=True, tracking=True, copy=False)

    is_published = fields.Boolean(
        string='Published',
        default=False,
        tracking=True,
        help='Visible to students when published'
    )

    publish_date = fields.Datetime(
        string='Publication Date',
        readonly=True,
        copy=False,
        help='When course was published'
    )

    # ========== CONTENT STRUCTURE ==========
    chapter_ids = fields.One2many(
        'lms.chapter',
        'course_id',
        string='Chapters',
        copy=True,  # Copy chapters when duplicating course
        help='Course chapters/modules'
    )

    chapter_count = fields.Integer(
        string='Chapters',
        compute='_compute_chapter_count',
        store=True
    )

    lesson_count = fields.Integer(
        string='Total Lessons',
        compute='_compute_lesson_count',
        store=True
    )

    # ========== ENROLLMENT & STUDENTS ==========
    enrollment_ids = fields.One2many(
        'lms.enrollment',
        'course_id',
        string='Enrollments'
    )

    enrollment_count = fields.Integer(
        string='Enrollments',
        compute='_compute_enrollment_count',
        store=True
    )

    student_count = fields.Integer(
        string='Active Students',
        compute='_compute_student_count',
        store=True,
        help='Students currently enrolled'
    )

    # ========== PRICING ==========
    price = fields.Monetary(
        string='Price',
        currency_field='currency_id',
        tracking=True,
        help='Course price (0 = free course)'
    )

    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id
    )

    is_free = fields.Boolean(
        string='Free Course',
        compute='_compute_is_free',
        store=True
    )

    # ========== RATINGS & REVIEWS ==========
    review_ids = fields.One2many(
        'lms.review',
        'course_id',
        string='Reviews'
    )

    rating_average = fields.Float(
        string='Average Rating',
        compute='_compute_rating',
        store=True,
        digits=(3, 2),  # e.g., 4.75
        help='Average student rating'
    )

    rating_count = fields.Integer(
        string='Number of Ratings',
        compute='_compute_rating',
        store=True
    )

    # ========== CERTIFICATES ==========
    has_certificate = fields.Boolean(
        string='Issues Certificate',
        default=True,
        help='Students receive certificate upon completion'
    )

    certificate_template_id = fields.Many2one(
        'lms.certificate.template',
        string='Certificate Template',
        help='Template used for certificate generation'
    )

    # ========== PREREQUISITES ==========
    prerequisite_ids = fields.Many2many(
        'lms.course',
        'lms_course_prerequisite_rel',
        'course_id',
        'prerequisite_id',
        string='Prerequisites',
        help='Courses required before enrolling'
    )

    prerequisite_count = fields.Integer(
        string='Prerequisites',
        compute='_compute_prerequisite_count'
    )

    # ========== MEDIA ==========
    cover_image = fields.Binary(
        string='Cover Image',
        attachment=True,
        help='Course thumbnail (recommended: 1280x720)'
    )

    cover_image_filename = fields.Char(string='Cover Image Filename')

    # ========== METADATA ==========
    sequence = fields.Integer(string='Sequence', default=10)
    active = fields.Boolean(string='Active', default=True)

    # ========== COMPUTED METHODS ==========

    @api.depends('chapter_ids')
    def _compute_chapter_count(self):
        for course in self:
            course.chapter_count = len(course.chapter_ids)

    @api.depends('chapter_ids.lesson_ids')
    def _compute_lesson_count(self):
        for course in self:
            course.lesson_count = len(course.chapter_ids.lesson_ids)

    @api.depends('enrollment_ids')
    def _compute_enrollment_count(self):
        for course in self:
            course.enrollment_count = len(course.enrollment_ids)

    @api.depends('enrollment_ids.state')
    def _compute_student_count(self):
        for course in self:
            course.student_count = len(course.enrollment_ids.filtered(
                lambda e: e.state in ['enrolled', 'in_progress']
            ))

    @api.depends('review_ids.rating')
    def _compute_rating(self):
        for course in self:
            if course.review_ids:
                ratings = course.review_ids.mapped('rating')
                course.rating_average = sum(ratings) / len(ratings)
                course.rating_count = len(ratings)
            else:
                course.rating_average = 0.0
                course.rating_count = 0

    @api.depends('price')
    def _compute_is_free(self):
        for course in self:
            course.is_free = course.price == 0

    @api.depends('prerequisite_ids')
    def _compute_prerequisite_count(self):
        for course in self:
            course.prerequisite_count = len(course.prerequisite_ids)

    # ========== CONSTRAINTS ==========

    _sql_constraints = [
        ('code_unique', 'unique(code)', 'Course code must be unique!'),
        ('price_positive', 'check(price >= 0)', 'Price cannot be negative!'),
        ('duration_positive', 'check(duration_hours >= 0)', 'Duration cannot be negative!'),
    ]

    @api.constrains('prerequisite_ids')
    def _check_prerequisite_recursion(self):
        """Prevent course from being its own prerequisite."""
        for course in self:
            if course in course.prerequisite_ids:
                raise ValidationError(_('A course cannot be its own prerequisite!'))

    # ========== CRUD METHODS ==========

    @api.model
    def create(self, vals):
        """Override create to generate course code."""
        if vals.get('code', 'New') == 'New':
            vals['code'] = self.env['ir.sequence'].next_by_code('lms.course') or 'New'
        return super(LmsCourse, self).create(vals)

    # ========== ACTION METHODS ==========

    def action_publish(self):
        """Publish course and make visible to students."""
        for course in self:
            if course.state == 'draft':
                course.write({
                    'state': 'published',
                    'is_published': True,
                    'publish_date': fields.Datetime.now()
                })
                course.message_post(body=_('Course published!'))

    def action_unpublish(self):
        """Unpublish course (hide from students)."""
        for course in self:
            if course.state == 'published':
                course.write({
                    'state': 'draft',
                    'is_published': False
                })
                course.message_post(body=_('Course unpublished!'))

    def action_archive_course(self):
        """Archive course (keep data but mark inactive)."""
        for course in self:
            course.write({'state': 'archived', 'active': False})
            course.message_post(body=_('Course archived!'))
```

**Key Learning Points**:

1. **Model Inheritance**:

   ```python
   _inherit = ['mail.thread', 'mail.activity.mixin']
   ```

   - Adds messaging/chatter features
   - Adds activity scheduling

2. **Tracking Changes**:

   ```python
   name = fields.Char(tracking=True)
   ```

   - Records changes in chatter
   - Shows "Name changed from X to Y"

3. **Monetary Fields**:

   ```python
   price = fields.Monetary(currency_field='currency_id')
   currency_id = fields.Many2one('res.currency')
   ```

   - Always pair Monetary with currency_id
   - Supports multi-currency

4. **Action Methods**:
   - Methods starting with `action_` can be called from UI buttons
   - Use `self.write()` to update records
   - Use `self.message_post()` to add chatter messages

### Step 3: Create Course Tag Model

Simple model for course tags (lightweight, no complexity).

**File**: `cloud_lms/models/course_tag.py`

```python
# -*- coding: utf-8 -*-
from odoo import models, fields


class LmsCourseTag(models.Model):
    """Tags for categorizing and filtering courses."""
    _name = 'lms.course.tag'
    _description = 'Course Tag'
    _order = 'name'

    name = fields.Char(string='Tag Name', required=True, translate=True)
    color = fields.Integer(string='Color Index', default=0)

    _sql_constraints = [
        ('name_unique', 'unique(name)', 'Tag name must be unique!')
    ]
```

### Step 4: Update Model **init**.py

Import all model files.

**File**: `cloud_lms/models/__init__.py`

```python
# -*- coding: utf-8 -*-
from . import course_category
from . import course
from . import course_tag
```

### Step 5: Create Data File for Sequence

Course codes need auto-numbering (COURSE001, COURSE002, etc.).

**File**: `cloud_lms/data/sequence.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="1">
        <!-- Course Code Sequence -->
        <record id="seq_lms_course" model="ir.sequence">
            <field name="name">LMS Course Sequence</field>
            <field name="code">lms.course</field>
            <field name="prefix">COURSE</field>
            <field name="padding">5</field>
            <field name="number_increment">1</field>
            <field name="number_next">1</field>
        </record>
    </data>
</odoo>
```

**Explanation**:

- `noupdate="1"` - Only create if doesn't exist (safe for updates)
- `prefix="COURSE"` - Code starts with "COURSE"
- `padding="5"` - Number is 5 digits: COURSE00001
- Result: COURSE00001, COURSE00002, COURSE00003...

### Step 6: Update Manifest

Add the sequence data file.

**File**: `cloud_lms/__manifest__.py`

Update the `'data'` section:

```python
    'data': [
        # Data files
        'data/sequence.xml',

        # Views will be added in next step
        # 'views/menu.xml',
        # 'views/course_view.xml',
    ],
```

---

## ✅ Validation Checklist

### Code Structure

```
☐ course_category.py created with all fields
☐ course.py created with all fields
☐ course_tag.py created
☐ models/__init__.py updated
☐ data/sequence.xml created
☐ __manifest__.py updated
```

### Testing

1. **Upgrade Module**:

```python
# In Odoo UI:
# Apps → EduFlow LMS → Upgrade
```

2. **Check Database Tables**:

```sql
-- In PostgreSQL or Odoo shell
SELECT tablename FROM pg_tables WHERE tablename LIKE 'lms_%';

-- Should show:
-- lms_course
-- lms_course_category
-- lms_course_tag
-- lms_course_prerequisite_rel (many2many relation)
-- lms_course_tag_rel (many2many relation)
```

3. **Test in Python Shell** (Odoo → Settings → Technical → Python Code):

```python
# Create a category
category = env['lms.course.category'].create({
    'name': 'Programming',
    'code': 'PROG',
    'description': 'All programming courses'
})

# Create a course
course = env['lms.course'].create({
    'name': 'Python for Beginners',
    'category_id': category.id,
    'level': 'beginner',
    'price': 49.99,
    'duration_hours': 10.5
})

print(course.code)  # Should print: COURSE00001
print(course.instructor_name)  # Should print: your name
```

4. **Check Chatter**:
   - If you can see messages, `mail.thread` inheritance works! ✅

---

## 🐛 Common Issues

### Issue: "Model lms.chapter doesn't exist"

**Cause**: Referenced model not created yet (chapter_ids field)
**Solution**: Comment out chapter-related fields for now, uncomment in Phase 3

### Issue: "No sequence found"

**Symptom**: Course code stays "New"
**Solution**: Check sequence.xml loaded correctly in manifest

### Issue: "Foreign key violation"

**Symptom**: Can't delete category with courses
**Solution**: Expected! That's `ondelete='restrict'` working

---

## 📖 What You Learned

### Odoo Concepts

- ✅ Model creation with `models.Model`
- ✅ Field types and parameters
- ✅ Relationships: Many2one, One2many, Many2many
- ✅ Computed fields with `@api.depends`
- ✅ Constraints (SQL and Python)
- ✅ Model inheritance (`mail.thread`)
- ✅ Sequence generation
- ✅ Tracking field changes

### Real-World Skills

- Database design in Odoo
- ORM usage
- Business logic in models
- Data validation

---

**Next Phase**: Create basic views to see your data in the UI! → `phase-03-course-structure.md`

**Need deeper understanding?** → Review `learning/02-models-orm.md`
