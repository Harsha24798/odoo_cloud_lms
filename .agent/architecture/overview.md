# EduFlow LMS - System Architecture Overview

## 🏗️ Architecture Philosophy

The EduFlow LMS follows Odoo's **layered architecture** pattern with clear separation of concerns:

```
┌─────────────────────────────────────────────┐
│         Presentation Layer (Views)           │
│  QWeb Templates, XML Views, Portal Pages    │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│       Business Logic Layer (Models)         │
│  Python Models, Computed Fields, Actions    │
└──────────────────┬──────────────────────────┘
                   │
┌──────────────────▼──────────────────────────┐
│      Data Access Layer (ORM & Database)     │
│     PostgreSQL, ORM Queries, Relations      │
└─────────────────────────────────────────────┘
```

---

## 📐 Module Structure (Best Practices)

### Standard Odoo Module Layout

```
cloud_lms/
│
├── __init__.py                 # Package initializer - imports controllers & models
├── __manifest__.py             # Module metadata, dependencies, data files
│
├── models/                     # Business Logic Layer
│   ├── __init__.py            # Import all model files
│   ├── course.py              # lms.course model
│   ├── course_category.py     # lms.course.category model
│   ├── chapter.py             # lms.chapter model
│   ├── lesson.py              # lms.lesson model
│   ├── enrollment.py          # lms.enrollment model
│   ├── lesson_progress.py     # lms.lesson.progress model
│   ├── quiz.py                # lms.quiz model
│   ├── quiz_question.py       # lms.quiz.question model
│   ├── quiz_option.py         # lms.quiz.option model
│   ├── quiz_attempt.py        # lms.quiz.attempt model
│   ├── quiz_answer.py         # lms.quiz.answer model
│   ├── certificate.py         # lms.certificate model
│   ├── review.py              # lms.review model
│   ├── announcement.py        # lms.announcement model
│   └── discussion.py          # lms.discussion model
│
├── views/                      # Presentation Layer (UI)
│   ├── menu.xml               # Main menu structure
│   ├── course_view.xml        # Course views (tree, form, kanban)
│   ├── category_view.xml      # Category views
│   ├── chapter_view.xml       # Chapter views
│   ├── lesson_view.xml        # Lesson views
│   ├── enrollment_view.xml    # Enrollment views
│   ├── quiz_view.xml          # Quiz management views
│   ├── certificate_view.xml   # Certificate views
│   └── dashboard_template.xml # QWeb dashboard widgets
│
├── security/                   # Access Control Layer
│   ├── security.xml           # Groups, categories, record rules
│   └── ir.model.access.csv    # Model access rights (CRUD)
│
├── data/                       # Default Data & Configuration
│   ├── sequence.xml           # ID sequences (course codes, etc.)
│   ├── email_templates.xml    # Email notifications
│   ├── cron_jobs.xml          # Scheduled actions
│   └── default_data.xml       # Initial categories, templates
│
├── demo/                       # Demo/Test Data
│   ├── demo_categories.xml    # Sample categories
│   ├── demo_courses.xml       # Sample courses
│   └── demo_enrollments.xml   # Sample enrollments
│
├── controllers/                # Web Routes & API
│   ├── __init__.py
│   ├── main.py                # Main website routes
│   ├── portal.py              # Student portal routes
│   └── api.py                 # REST API endpoints
│
├── wizards/                    # Transient Models (Popups)
│   ├── __init__.py
│   ├── enrollment_wizard.py   # Bulk enrollment wizard
│   └── certificate_wizard.py  # Generate certificates wizard
│
├── report/                     # PDF Reports
│   ├── certificate_template.xml  # Certificate QWeb template
│   ├── progress_report.xml       # Student progress report
│   └── report.xml                 # Report action definitions
│
├── static/                     # Frontend Assets
│   ├── description/
│   │   ├── icon.png           # Module icon (256x256)
│   │   ├── banner.png         # Banner image
│   │   └── index.html         # Module description page
│   │
│   └── src/
│       ├── css/
│       │   ├── lms.css        # Custom styles
│       │   └── portal.css     # Portal-specific styles
│       │
│       ├── js/
│       │   ├── lms_widgets.js # Backend widgets
│       │   ├── video_player.js # Video player logic
│       │   └── quiz_timer.js   # Quiz timer component
│       │
│       ├── xml/
│       │   └── templates.xml   # OWL component templates
│       │
│       ├── img/
│       │   ├── default_cover.png
│       │   └── icons/
│       │
│       └── lib/                # Third-party libraries
│           ├── video.js/
│           └── chart.js/
│
└── tests/                      # Automated Tests
    ├── __init__.py
    ├── test_course.py         # Course model tests
    ├── test_enrollment.py     # Enrollment tests
    └── test_quiz.py           # Quiz logic tests
```

---

## 🔄 Data Flow Architecture

### 1. Student Enrollment Flow

```
┌────────────┐
│  Student   │
│ (Browser)  │
└─────┬──────┘
      │ 1. Browse Course
      ▼
┌─────────────────┐
│ Portal Template │ (views/portal/)
│  QWeb Render    │
└────────┬────────┘
         │ 2. Click "Enroll"
         ▼
┌──────────────────┐
│   Controller     │ (controllers/portal.py)
│ @http.route()    │
└────────┬─────────┘
         │ 3. Call Model Method
         ▼
┌──────────────────┐
│  lms.enrollment  │ (models/enrollment.py)
│    .create()     │────────┐
└────────┬─────────┘        │ 4. Create Record
         │                  │
         │ 5. Trigger       ▼
         │  Automation  ┌───────────┐
         └─────────────►│ Database  │
                        │PostgreSQL │
                        └───────────┘
         ┌──────────────────┘
         │ 6. Send Email
         ▼
┌──────────────────┐
│ mail.template    │ (data/email_templates.xml)
│  Email Service   │
└──────────────────┘
```

### 2. Lesson Progress Tracking

```
Student watches video
         │
         ▼
JavaScript updates position
         │
         ▼
AJAX call to controller
         │
         ▼
Update lms.lesson.progress
         │
         ├─► Update progress_percentage
         │
         ├─► Update time_spent_minutes
         │
         └─► Trigger: Check if lesson complete
                      │
                      ▼ (if complete)
              Update enrollment progress
                      │
                      ▼ (if all lessons complete)
              Mark enrollment as completed
                      │
                      ▼
              Generate certificate
```

### 3. Quiz Assessment Flow

```
Student starts quiz
    │
    ├─► Create lms.quiz.attempt (state='in_progress')
    │
Student answers questions
    │
    ├─► Create lms.quiz.answer records
    │   (one per question)
    │
Student submits quiz
    │
    ├─► Update attempt (state='submitted')
    │
    ├─► Auto-grade MCQ questions
    │   (compute is_correct, points_earned)
    │
    ├─► Calculate total score
    │   (sum points_earned / total_points * 100)
    │
    ├─► Check passing criteria
    │   (score_percentage >= quiz.passing_score)
    │
    ├─► Update enrollment grade
    │
    └─► Notify student (email + chatter)
```

---

## 🔐 Security Architecture

### Three-Layer Security Model

```
┌───────────────────────────────────────────────────┐
│            Layer 1: Groups (Roles)                 │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────┐│
│  │ LMS Admin    │  │ Instructor   │  │ Student  ││
│  │ (Full Access)│  │(Own Courses) │  │(Enrolled)││
│  └──────────────┘  └──────────────┘  └──────────┘│
└───────────────────────────────────────────────────┘
                      │
┌───────────────────────────────────────────────────┐
│     Layer 2: Access Rights (ir.model.access)       │
│  Model          | Admin | Instructor | Student    │
│  ─────────────────────────────────────────────────│
│  lms.course     | CRUD  |    CRUD    |   Read     │
│  lms.enrollment | CRUD  |    Read    |   Read     │
│  lms.quiz       | CRUD  |    CRUD    |   Read     │
│  lms.certificate| CRUD  |    Read    |   Read     │
└───────────────────────────────────────────────────┘
                      │
┌───────────────────────────────────────────────────┐
│    Layer 3: Record Rules (Row-Level Security)      │
│                                                     │
│  Instructor sees only: course.instructor_id = uid  │
│  Student sees only: enrolled courses               │
│  Admin sees: everything                            │
└───────────────────────────────────────────────────┘
```

### Security Implementation Pattern

**File**: `security/security.xml`

```xml
<record id="group_lms_instructor" model="res.groups">
    <field name="name">LMS Instructor</field>
    <field name="category_id" ref="module_category_lms"/>
</record>

<!-- Record Rule: Instructors see only their courses -->
<record id="lms_course_instructor_rule" model="ir.rule">
    <field name="name">Instructor: Own Courses Only</field>
    <field name="model_id" ref="model_lms_course"/>
    <field name="groups" eval="[(4, ref('group_lms_instructor'))]"/>
    <field name="domain_force">[('instructor_id', '=', user.id)]</field>
</record>
```

**File**: `security/ir.model.access.csv`

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_course_student,lms.course student,model_lms_course,group_lms_student,1,0,0,0
access_course_instructor,lms.course instructor,model_lms_course,group_lms_instructor,1,1,1,1
access_course_admin,lms.course admin,model_lms_course,base.group_system,1,1,1,1
```

---

## 🎨 View Architecture

### View Hierarchy & Inheritance

Odoo uses **view inheritance** for customization:

```
base.view_base_form
    │
    ├─► lms.course_view_form (Primary View)
    │       │
    │       ├─► Custom module adds field
    │       │   (inherits primary view)
    │       │
    │       └─► Another module hides field
    │           (inherits primary view)
    │
    └─► Applied in this order during render
```

### View Types for LMS

| View Type    | Purpose        | Use Case                       |
| ------------ | -------------- | ------------------------------ |
| **Tree**     | List view      | Course catalog, student list   |
| **Form**     | Detail view    | Edit course, view enrollment   |
| **Kanban**   | Card view      | Course cards with images       |
| **Search**   | Filters/groups | Filter by category, instructor |
| **Calendar** | Timeline       | Schedule lessons, deadlines    |
| **Pivot**    | Report table   | Course analytics               |
| **Graph**    | Charts         | Enrollment trends              |
| **Activity** | Task tracking  | Course to-dos                  |

### Portal vs Backend Views

```
Backend (Internal Users)          Portal (External Users)
─────────────────────            ──────────────────────
views/course_view.xml            views/portal_template.xml
- Full CRUD                      - Read-only
- All fields visible             - Limited fields
- Menu navigation                - Website navigation
- Advanced filters               - Simple search
```

---

## 🔌 Integration Architecture

### Odoo Standard Modules

```
cloud_lms Dependencies:
│
├─► base (Core)
│   └─► Models: res.users, res.company, res.currency
│
├─► mail (Messaging)
│   └─► Features: Chatter, activities, email templates
│
├─► web (Frontend)
│   └─► Features: UI widgets, actions, menus
│
├─► portal (External Access)
│   └─► Features: Customer/student portal
│
└─► Optional Integrations:
    ├─► website (Public website)
    ├─► website_sale (E-commerce)
    ├─► account (Accounting)
    ├─► hr (HR management)
    └─► calendar (Events)
```

### External Service Integrations

```
┌──────────────┐
│  cloud_lms   │
└──────┬───────┘
       │
       ├─► Payment Gateways
       │   ├─ Stripe API
       │   ├─ PayPal API
       │   └─ Razorpay API
       │
       ├─► Video Hosting
       │   ├─ YouTube API
       │   ├─ Vimeo API
       │   └─ AWS S3
       │
       ├─► Email Services
       │   ├─ SendGrid
       │   └─ Mailgun
       │
       └─► Analytics
           ├─ Google Analytics
           └─ Mixpanel
```

---

## 📊 Database Architecture

### Table Relationships

```sql
lms_course (Master)
    │
    ├──< lms_chapter (1:N)
    │      │
    │      └──< lms_lesson (1:N)
    │             │
    │             └──< lms_lesson_progress (1:N)
    │
    ├──< lms_enrollment (1:N)
    │      │
    │      ├──< lms_lesson_progress (1:N)
    │      ├──< lms_quiz_attempt (1:N)
    │      └──< lms_certificate (1:1)
    │
    ├──< lms_review (1:N)
    │
    └──< lms_announcement (1:N)

lms_quiz
    │
    ├──< lms_quiz_question (1:N)
    │      │
    │      └──< lms_quiz_option (1:N)
    │
    └──< lms_quiz_attempt (1:N)
           │
           └──< lms_quiz_answer (1:N)
```

### Indexing Strategy

**High-Performance Queries**:

```sql
-- Most frequent queries:
SELECT * FROM lms_enrollment WHERE student_id = ? AND state = 'enrolled'
SELECT * FROM lms_course WHERE category_id = ? AND is_published = true
SELECT * FROM lms_lesson_progress WHERE enrollment_id = ?

-- Indexes needed:
CREATE INDEX idx_enrollment_student_state ON lms_enrollment(student_id, state);
CREATE INDEX idx_course_category_published ON lms_course(category_id, is_published);
CREATE INDEX idx_progress_enrollment ON lms_lesson_progress(enrollment_id);
```

---

## 🚀 Performance Architecture

### Caching Strategy

```python
# Model-level caching
class LmsCourse(models.Model):
    @tools.ormcache('self.id')  # Cache method result
    def _get_lesson_count(self):
        return len(self.chapter_ids.lesson_ids)

# View-level caching
# Use stored=True for frequently accessed computed fields
rating_average = fields.Float(compute='_compute_rating', store=True)
```

### Query Optimization

```python
# ❌ Bad: N+1 queries
for course in courses:
    print(course.instructor_id.name)  # Database query per course

# ✅ Good: Single query with prefetch
courses = self.env['lms.course'].search([]).with_context(prefetch_fields=True)
for course in courses:
    print(course.instructor_id.name)  # Cached
```

### Asynchronous Processing

```python
# Use cron jobs for heavy operations
<record id="cron_send_enrollment_reminders" model="ir.cron">
    <field name="name">Send Enrollment Reminders</field>
    <field name="model_id" ref="model_lms_enrollment"/>
    <field name="state">code</field>
    <field name="code">model.send_enrollment_reminders()</field>
    <field name="interval_number">1</field>
    <field name="interval_type">days</field>
</record>
```

---

## 🔄 State Management

### Course Lifecycle

```
┌───────┐  publish   ┌───────────┐  archive  ┌──────────┐
│ draft ├───────────►│ published ├──────────►│ archived │
└───┬───┘            └─────┬─────┘            └────┬─────┘
    │                      │                       │
    │ unpublish            │ unpublish             │
    └──────────────────────┘                       │
                                                   │
    ┌───────────────────────────────────────────────┘
    │ reactivate
    ▼
┌───────┐
│ draft │
└───────┘
```

### Enrollment States

```
enrolled → in_progress → completed
    │            │            │
    ├────────────┼────────────┴─► expired
    │            │
    └────────────┴───────────────► canceled
```

---

## 📝 Code Organization Best Practices

### 1. Model Field Grouping

```python
class LmsCourse(models.Model):
    # ========== BASIC INFORMATION ==========
    name = fields.Char()
    code = fields.Char()

    # ========== RELATIONSHIPS ==========
    category_id = fields.Many2one()
    chapter_ids = fields.One2many()

    # ========== COMPUTED FIELDS ==========
    chapter_count = fields.Integer(compute='_compute_chapter_count')

    # ========== METHODS ==========
    @api.depends('chapter_ids')
    def _compute_chapter_count(self):
        pass
```

### 2. Method Naming Conventions

```python
# Computed methods
def _compute_field_name(self):
    pass

# Constraint methods
def _check_constraint_name(self):
    pass

# Action methods (callable from UI)
def action_do_something(self):
    pass

# Override methods
@api.model
def create(self, vals):
    pass

def write(self, vals):
    pass
```

### 3. File Naming

| Model               | File Name          | Class Name        |
| ------------------- | ------------------ | ----------------- |
| lms.course          | course.py          | LmsCourse         |
| lms.course.category | course_category.py | LmsCourseCategory |
| lms.lesson.progress | lesson_progress.py | LmsLessonProgress |

---

## 🧪 Testing Architecture

```
tests/
├── test_course.py         # Unit tests for course model
├── test_enrollment.py     # Enrollment logic tests
├── test_quiz.py           # Quiz grading tests
└── test_security.py       # Access rights tests

# Run tests:
odoo-bin -c odoo.conf --test-enable --stop-after-init -i cloud_lms
```

---

**Next**: See `naming-conventions.md` for coding standards and `design-patterns.md` for common patterns.
