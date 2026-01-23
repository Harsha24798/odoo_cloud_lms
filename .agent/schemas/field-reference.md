# Odoo Field Types Reference Guide

## Quick Reference for LMS Development

This guide explains all Odoo field types you'll use in the LMS project with real examples from your existing modules.

---

## 1. Basic Data Types

### Char - Short Text

```python
# Syntax
name = fields.Char(string='Display Name', required=True, size=200)

# Real Examples from om_hospital
ref = fields.Char(string='Reference', default='New')
name = fields.Char(string='Name', required=True, tracking=True)

# LMS Usage
course_code = fields.Char(string='Course Code', required=True, copy=False)
verification_code = fields.Char(string='Verification Code', readonly=True)

# Parameters
- size: Max characters (default: unlimited)
- required: Must have value
- copy: Include when duplicating record (default: True)
- readonly: Cannot edit
- default: Default value or lambda function
- tracking: Track changes in chatter (requires mail.thread)
```

### Text - Long Text

```python
# Syntax
description = fields.Text(string='Description')

# Real Examples from real_estate_ads
description = fields.Text(string='Description')
notes = fields.Text(string='Notes')

# LMS Usage
student_notes = fields.Text(string='My Notes')
instructor_feedback = fields.Text(string='Feedback')

# When to use: Multi-line text without formatting
```

### Html - Rich Text Editor

```python
# Syntax
content = fields.Html(string='Content', sanitize=True)

# Real Examples from om_hospital
description = fields.Html(string='Description')

# LMS Usage
lesson_content = fields.Html(string='Lesson Content', sanitize=True)
announcement_content = fields.Html(string='Announcement', required=True)

# Parameters
- sanitize: Remove unsafe HTML (default: True)
- sanitize_tags: Remove specific tags
- strip_style: Remove inline styles
```

### Integer - Whole Numbers

```python
# Syntax
age = fields.Integer(string='Age', default=0)

# Real Examples from om_hospital
age = fields.Integer(string='Age', tracking=True, inverse='_inverse_age')

# LMS Usage
max_attempts = fields.Integer(string='Max Attempts', default=0)  # 0 = unlimited
question_count = fields.Integer(string='Total Questions', compute='_compute_question_count')
sequence = fields.Integer(string='Sequence', default=10)

# Common uses: counters, sequence, age, year
```

### Float - Decimal Numbers

```python
# Syntax
price = fields.Float(string='Price', digits=(16, 2))

# Real Examples from real_estate_ads
expected_price = fields.Float(string='Expected Price', required=True)
selling_price = fields.Float(string='Selling Price', readonly=True)

# LMS Usage
progress_percentage = fields.Float(string='Progress %', compute='_compute_progress', store=True)
rating_average = fields.Float(string='Average Rating', digits=(3, 2))  # 4.75
duration_hours = fields.Float(string='Duration (hours)', digits=(5, 2))

# Parameters
- digits: (total_digits, decimal_places)
- Default: (16, 2) for currency
```

### Boolean - True/False

```python
# Syntax
active = fields.Boolean(string='Active', default=True)

# Real Examples from om_hospital
active = fields.Boolean(string='Active', default=True, tracking=True)
is_birthday = fields.Boolean(string='Birthday', compute='_compute_is_birthday')

# LMS Usage
is_published = fields.Boolean(string='Published', default=False)
has_certificate = fields.Boolean(string='Issues Certificate', default=True)
is_mandatory = fields.Boolean(string='Mandatory Lesson', default=True)
allow_download = fields.Boolean(string='Allow Download', default=False)

# UI: Displayed as checkbox
```

---

## 2. Date & Time Fields

### Date

```python
# Syntax
date_field = fields.Date(string='Date', default=fields.Date.today)

# Real Examples from om_hospital
date_of_birth = fields.Date(string='Date of Birth', tracking=True)
appointment_date = fields.Date(string='Appointment Date', required=True)

# LMS Usage
enrollment_date = fields.Date(string='Enrollment Date', default=fields.Date.today)
expiry_date = fields.Date(string='Access Expires On')
publish_date = fields.Date(string='Publish Date')

# Useful defaults:
- fields.Date.today
- fields.Date.context_today(self)
```

### Datetime

```python
# Syntax
datetime_field = fields.Datetime(string='DateTime', default=fields.Datetime.now)

# Real Examples from om_hospital
appointment_datetime = fields.Datetime(string='Appointment DateTime', default=fields.Datetime.now)

# LMS Usage
start_time = fields.Datetime(string='Quiz Start Time', required=True)
completion_date = fields.Datetime(string='Completed On', readonly=True)
last_activity_date = fields.Datetime(string='Last Activity')

# Useful defaults:
- fields.Datetime.now
- lambda self: fields.Datetime.now()
```

---

## 3. Selection - Dropdown

### Simple Selection

```python
# Syntax
state = fields.Selection([
    ('option1', 'Display Label 1'),
    ('option2', 'Display Label 2'),
], string='State', default='option1')

# Real Examples from om_hospital
gender = fields.Selection([
    ('male', 'Male'),
    ('female', 'Female'),
    ('others', 'Others')
], string='Gender', tracking=True)

state = fields.Selection([
    ('draft', 'Draft'),
    ('confirmed', 'Confirmed'),
    ('ongoing', 'Ongoing'),
    ('done', 'Done'),
    ('canceled', 'Canceled')
], string='Status', default='draft', required=True)

# LMS Usage Examples

# Course level
level = fields.Selection([
    ('beginner', 'Beginner'),
    ('intermediate', 'Intermediate'),
    ('advanced', 'Advanced'),
    ('expert', 'Expert')
], string='Difficulty Level', default='beginner', required=True)

# Course state
state = fields.Selection([
    ('draft', 'Draft'),
    ('published', 'Published'),
    ('archived', 'Archived')
], string='Status', default='draft', tracking=True)

# Lesson type
lesson_type = fields.Selection([
    ('video', 'Video'),
    ('document', 'Document/PDF'),
    ('text', 'Text Content'),
    ('quiz', 'Quiz'),
    ('scorm', 'SCORM Package')
], string='Lesson Type', required=True)

# Quiz type
quiz_type = fields.Selection([
    ('practice', 'Practice Quiz'),
    ('graded', 'Graded Assignment'),
    ('exam', 'Final Exam')
], string='Quiz Type', default='practice')

# Question type
question_type = fields.Selection([
    ('mcq', 'Multiple Choice'),
    ('true_false', 'True/False'),
    ('fill_blank', 'Fill in the Blank'),
    ('essay', 'Essay/Long Answer')
], string='Question Type', required=True)

# Parameters
- required: Must select value
- default: Default selection
- tracking: Track changes (requires mail.thread)
```

### Dynamic Selection (Method)

```python
# Syntax
field = fields.Selection(selection='_get_selection_options')

def _get_selection_options(self):
    return [
        ('option1', 'Label 1'),
        ('option2', 'Label 2')
    ]

# Example: Load from configuration
language = fields.Selection(selection='_get_available_languages', string='Language')

@api.model
def _get_available_languages(self):
    return self.env['res.lang'].get_installed()
```

---

## 4. Relational Fields

### Many2one - Link to Single Record

```python
# Syntax
related_id = fields.Many2one('other.model', string='Related Record')

# Real Examples from om_hospital
doctor_id = fields.Many2one('hr.employee', string='Doctor', domain=[('job_id.name', '=', 'Doctor')])
patient_id = fields.Many2one('hospital.patient', string='Patient', required=True)

# Real Examples from real_estate_ads
property_type_id = fields.Many2one('estate.property.type', string='Property Type', required=True)
seller_id = fields.Many2one('res.users', string='Seller', default=lambda self: self.env.user)

# LMS Usage
course_id = fields.Many2one('lms.course', string='Course', required=True, ondelete='cascade')
instructor_id = fields.Many2one('res.users', string='Instructor', domain=[('groups_id', 'in', [ref('cloud_lms.group_lms_instructor')])])
student_id = fields.Many2one('res.users', string='Student', required=True, ondelete='restrict')
category_id = fields.Many2one('lms.course.category', string='Category', required=True)

# Parameters
- required: Must link to a record
- ondelete: 'cascade'/'restrict'/'set null' (what happens when linked record deleted)
- domain: Filter available records
- default: Default record or lambda
- context: Pass context to linked model
```

### One2many - Reverse Many2one

```python
# Syntax
# In parent model:
child_ids = fields.One2many('child.model', 'parent_id', string='Children')

# In child model:
parent_id = fields.Many2one('parent.model', string='Parent')

# Real Examples from om_hospital
appointment_ids = fields.One2many('hospital.appointment', 'patient_id', string='Appointments')

# Real Examples from real_estate_ads
offer_ids = fields.One2many('estate.property.offer', 'property_id', string='Offers')
tag_ids = fields.Many2many('estate.property.tag', string='Property Tags')

# LMS Usage
# In lms.course:
chapter_ids = fields.One2many('lms.chapter', 'course_id', string='Chapters')
enrollment_ids = fields.One2many('lms.enrollment', 'course_id', string='Enrollments')
review_ids = fields.One2many('lms.review', 'course_id', string='Reviews')

# In lms.chapter:
lesson_ids = fields.One2many('lms.lesson', 'chapter_id', string='Lessons')

# In lms.enrollment:
lesson_progress_ids = fields.One2many('lms.lesson.progress', 'enrollment_id', string='Lesson Progress')
quiz_attempt_ids = fields.One2many('lms.quiz.attempt', 'enrollment_id', string='Quiz Attempts')

# UI: Displayed as list/tree view inside form
```

### Many2many - Link Multiple Records Both Ways

```python
# Syntax
related_ids = fields.Many2many(
    'other.model',           # Related model
    'relation_table',        # Junction table name (optional, auto-generated)
    'this_id',              # Column for this model
    'other_id',             # Column for other model
    string='Related Records'
)

# Real Examples from real_estate_ads
tag_ids = fields.Many2many('estate.property.tag', string='Property Tags')

# LMS Usage
# Course tags
tag_ids = fields.Many2many('lms.course.tag', 'lms_course_tag_rel', 'course_id', 'tag_id', string='Tags')

# Course prerequisites (self-relation)
prerequisite_ids = fields.Many2many(
    'lms.course',
    'lms_course_prerequisite_rel',
    'course_id',
    'prerequisite_id',
    string='Prerequisites'
)

# Quiz answer options
selected_option_ids = fields.Many2many(
    'lms.quiz.option',
    'lms_answer_option_rel',
    'answer_id',
    'option_id',
    string='Selected Options'
)

# UI: Displayed as tags or multiple selection
```

---

## 5. Computed Fields

### Basic Computed Field

```python
# Syntax
computed_field = fields.Type(string='Label', compute='_compute_method_name', store=True)

@api.depends('dependency_field1', 'dependency_field2')
def _compute_method_name(self):
    for record in self:
        record.computed_field = # calculation logic

# Real Examples from om_hospital
age = fields.Integer(string='Age', compute='_compute_age', inverse='_inverse_age', search='_search_age', store=True)

@api.depends('date_of_birth')
def _compute_age(self):
    for patient in self:
        if patient.date_of_birth:
            today = fields.Date.today()
            patient.age = today.year - patient.date_of_birth.year
        else:
            patient.age = 0

# Real Examples from real_estate_ads
total_area = fields.Integer(string='Total Area', compute='_compute_total_area', store=True)

@api.depends('living_area', 'garden_area')
def _compute_total_area(self):
    for prop in self:
        prop.total_area = prop.living_area + prop.garden_area

# LMS Usage Examples

# Course rating average
rating_average = fields.Float(string='Average Rating', compute='_compute_rating', store=True, digits=(3, 2))

@api.depends('review_ids.rating')
def _compute_rating(self):
    for course in self:
        if course.review_ids:
            course.rating_average = sum(course.review_ids.mapped('rating')) / len(course.review_ids)
        else:
            course.rating_average = 0.0

# Enrollment progress
progress_percentage = fields.Float(string='Progress %', compute='_compute_progress', store=True)

@api.depends('lesson_progress_ids.state', 'course_id.chapter_ids.lesson_ids')
def _compute_progress(self):
    for enrollment in self:
        total_lessons = len(enrollment.course_id.chapter_ids.lesson_ids.filtered('is_mandatory'))
        if total_lessons:
            completed = len(enrollment.lesson_progress_ids.filtered(lambda p: p.state == 'completed'))
            enrollment.progress_percentage = (completed / total_lessons) * 100
        else:
            enrollment.progress_percentage = 0.0

# Quiz score percentage
score_percentage = fields.Float(string='Score %', compute='_compute_score', store=True)

@api.depends('score_points', 'quiz_id.total_points')
def _compute_score(self):
    for attempt in self:
        if attempt.quiz_id.total_points:
            attempt.score_percentage = (attempt.score_points / attempt.quiz_id.total_points) * 100
        else:
            attempt.score_percentage = 0.0

# Parameters
- compute: Method name (string)
- store: Save in database (default: False)
- readonly: Usually True for computed fields
- @api.depends: Fields that trigger recomputation
```

### Computed Field with Inverse

```python
# Allows writing to computed field (two-way)
age = fields.Integer(compute='_compute_age', inverse='_inverse_age', store=True)

@api.depends('date_of_birth')
def _compute_age(self):
    # Calculate age from DOB
    pass

def _inverse_age(self):
    # Calculate DOB from age
    for record in self:
        if record.age:
            record.date_of_birth = fields.Date.today() - timedelta(days=record.age * 365)
```

---

## 6. Related Fields (Shortcuts)

```python
# Syntax
related_field = fields.Type(related='path.to.field', store=True, readonly=False)

# Real Example from om_hospital
patient_age = fields.Integer(string='Patient Age', related='patient_id.age', store=True)

# LMS Usage
# In lms.lesson (access course from chapter)
course_id = fields.Many2one('lms.course', related='chapter_id.course_id', store=True, readonly=True)

# In lms.certificate (access student from enrollment)
student_id = fields.Many2one('res.users', related='enrollment_id.student_id', store=True, readonly=True)
course_id = fields.Many2one('lms.course', related='enrollment_id.course_id', store=True, readonly=True)

# In lms.lesson.progress (shortcuts)
student_id = fields.Many2one('res.users', related='enrollment_id.student_id', store=True)
course_id = fields.Many2one('lms.course', related='lesson_id.course_id', store=True)

# In lms.quiz.attempt
student_id = fields.Many2one('res.users', related='enrollment_id.student_id', store=True, readonly=True)

# Parameters
- related: Dot-notation path to field
- store: Save in DB (recommended for filtering/searching)
- readonly: Usually False if you want to edit through related field
```

---

## 7. Binary Fields (Files/Images)

### Binary - File Upload

```python
# Syntax
file_field = fields.Binary(string='File', attachment=True)
filename_field = fields.Char(string='Filename')

# Real Examples from om_hospital
image = fields.Binary(string='Patient Image', attachment=True)

# LMS Usage
cover_image = fields.Binary(string='Course Cover', attachment=True)
image_filename = fields.Char(string='Image Filename')

video_file = fields.Binary(string='Video Upload', attachment=True)
document_file = fields.Binary(string='PDF Document', attachment=True)
document_filename = fields.Char(string='Filename')

certificate_file = fields.Binary(string='Certificate PDF', attachment=False)
signature_image = fields.Binary(string='Signature', attachment=True)

# Parameters
- attachment: Store in ir.attachment (recommended for large files)
- Always pair with a Char field for filename
```

### Image Field (Special Binary)

```python
# Optimized for images with automatic thumbnails
image_1920 = fields.Image(string='Image', max_width=1920, max_height=1920)
image_128 = fields.Image(related='image_1920', max_width=128, max_height=128, store=True)
image_512 = fields.Image(related='image_1920', max_width=512, max_height=512, store=True)

# LMS Usage
instructor_image = fields.Image(string='Profile Photo', max_width=1024, max_height=1024)
instructor_image_small = fields.Image(related='instructor_image', max_width=128, max_height=128, store=True)
```

---

## 8. Special Fields

### Monetary - Currency Fields

```python
# Syntax
amount = fields.Monetary(string='Amount', currency_field='currency_id')
currency_id = fields.Many2one('res.currency', string='Currency')

# LMS Usage
price = fields.Monetary(string='Course Price', currency_field='currency_id', tracking=True)
currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
```

### Reference - Dynamic Model Link

```python
# Rarely used - link to any model
reference = fields.Reference(
    selection=[
        ('res.users', 'User'),
        ('res.partner', 'Partner')
    ],
    string='Reference'
)
```

---

## 9. Field Parameters Summary

### Common Parameters (All Fields)

```python
field = fields.Type(
    string='Display Label',      # UI label
    required=True,                # Mandatory field
    readonly=True,                # Cannot edit
    copy=False,                   # Exclude from duplication
    default='value',              # Default value or lambda
    help='Tooltip text',          # Help text on hover
    index=True,                   # Create DB index
    store=True,                   # Store in database (for computed)
    groups='module.group_id',     # Restrict visibility
)
```

### Tracking Changes (mail.thread required)

```python
name = fields.Char(tracking=True)  # Track in chatter
state = fields.Selection(tracking=10)  # Track with priority

# In model class:
_inherit = ['mail.thread', 'mail.activity.mixin']
```

### Domain Filtering (Many2one, One2many, Many2many)

```python
# Static domain
instructor_id = fields.Many2one('res.users', domain=[('is_instructor', '=', True)])

# Dynamic domain
course_id = fields.Many2one('lms.course', domain="[('state', '=', 'published'), ('category_id', '=', category_id)]")

# Domain from context
lesson_id = fields.Many2one('lms.lesson', domain="[('chapter_id', '=', chapter_id)]")
```

---

## 10. Quick Cheat Sheet

| Purpose    | Field Type  | Example                   |
| ---------- | ----------- | ------------------------- |
| Short text | `Char`      | Name, Code, Title         |
| Long text  | `Text`      | Description, Notes        |
| Rich text  | `Html`      | Content, Instructions     |
| Number     | `Integer`   | Age, Count, Sequence      |
| Decimal    | `Float`     | Price, Rating, Percentage |
| Yes/No     | `Boolean`   | Active, Published         |
| Date only  | `Date`      | Birth Date, Expiry        |
| Date+Time  | `Datetime`  | Created, Updated          |
| Dropdown   | `Selection` | State, Type, Level        |
| Link one   | `Many2one`  | Course, Student           |
| Link many  | `One2many`  | Chapters, Lessons         |
| Link both  | `Many2many` | Tags, Prerequisites       |
| Calculated | `Compute`   | Average, Total, Count     |
| Shortcut   | `Related`   | student_id.name           |
| File/Image | `Binary`    | PDF, Video, Image         |
| Money      | `Monetary`  | Price, Amount             |

---

**Next**: See model implementation in `phases/phase-02-basic-models.md`
