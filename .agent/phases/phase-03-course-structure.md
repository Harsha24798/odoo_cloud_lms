# Phase 3: Course Structure - Chapter & Lesson Models

**Duration**: 4 days  
**Complexity**: ⭐⭐ Intermediate  
**Prerequisites**: Phase 1 & 2 completed

---

## 🎯 Learning Objectives

By the end of this phase, you will:

- ✅ Create hierarchical models (Course → Chapter → Lesson)
- ✅ Implement different lesson types (video, document, text, quiz)
- ✅ Use related fields to access parent data
- ✅ Create complex computed fields with multiple dependencies
- ✅ Implement file upload fields (Binary)
- ✅ Create basic views for all models
- ✅ Understand model ordering and sequences

---

## 📚 Concepts to Learn

### 1. Hierarchical Data Structure

In our LMS:

```
Course
  ├─ Chapter 1
  │    ├─ Lesson 1.1 (Video)
  │    ├─ Lesson 1.2 (Document)
  │    └─ Lesson 1.3 (Quiz)
  ├─ Chapter 2
  │    ├─ Lesson 2.1 (Text)
  │    └─ Lesson 2.2 (Video)
```

This is implemented using:

- **Many2one** (bottom-up): Lesson → Chapter → Course
- **One2many** (top-down): Course → Chapters → Lessons

### 2. Related Fields

Access parent data without extra queries:

```python
# In lms.lesson
course_id = fields.Many2one('lms.course', related='chapter_id.course_id')
# Now lesson.course_id gives direct access to course!
```

### 3. Selection Fields for Types

Different lesson types use Selection field:

```python
lesson_type = fields.Selection([
    ('video', 'Video'),
    ('document', 'PDF/Document'),
    ('text', 'Text Content'),
    ('quiz', 'Quiz')
])
```

### 4. Conditional Field Visibility

Show/hide fields based on lesson type:

```xml
<field name="video_url" attrs="{'invisible': [('lesson_type', '!=', 'video')]}"/>
```

---

## 🛠️ Step-by-Step Implementation

### Step 1: Create Chapter Model

Chapters organize lessons into logical sections.

**File**: `cloud_lms/models/chapter.py`

```python
# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LmsChapter(models.Model):
    """
    Course chapters/modules that contain lessons.
    Provides organization structure for course content.
    """
    _name = 'lms.chapter'
    _description = 'LMS Chapter'
    _order = 'course_id, sequence, id'
    _inherit = ['mail.thread']

    # ========== BASIC INFORMATION ==========
    name = fields.Char(
        string='Chapter Title',
        required=True,
        tracking=True,
        translate=True,
        help='Chapter/module title'
    )

    description = fields.Html(
        string='Chapter Overview',
        sanitize=True,
        help='Brief description of chapter content'
    )

    # ========== RELATIONSHIPS ==========
    course_id = fields.Many2one(
        'lms.course',
        string='Course',
        required=True,
        ondelete='cascade',
        tracking=True,
        help='Parent course'
    )

    lesson_ids = fields.One2many(
        'lms.lesson',
        'chapter_id',
        string='Lessons',
        help='Lessons in this chapter'
    )

    # ========== COMPUTED FIELDS ==========
    lesson_count = fields.Integer(
        string='Number of Lessons',
        compute='_compute_lesson_count',
        store=True,
        help='Total lessons in chapter'
    )

    duration_minutes = fields.Float(
        string='Total Duration (Minutes)',
        compute='_compute_duration',
        store=True,
        help='Sum of all lesson durations'
    )

    # ========== SETTINGS ==========
    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Display order within course'
    )

    is_locked = fields.Boolean(
        string='Locked',
        default=False,
        help='Requires completion of previous chapter'
    )

    active = fields.Boolean(
        string='Active',
        default=True,
        help='Uncheck to archive'
    )

    # ========== COMPUTED METHODS ==========

    @api.depends('lesson_ids')
    def _compute_lesson_count(self):
        """Count lessons in chapter."""
        for chapter in self:
            chapter.lesson_count = len(chapter.lesson_ids)

    @api.depends('lesson_ids.duration_minutes')
    def _compute_duration(self):
        """Calculate total duration of all lessons."""
        for chapter in self:
            chapter.duration_minutes = sum(chapter.lesson_ids.mapped('duration_minutes'))

    # ========== CONSTRAINTS ==========

    _sql_constraints = [
        ('check_duration', 'check(duration_minutes >= 0)', 'Duration cannot be negative!'),
    ]

    # ========== DISPLAY ==========

    def name_get(self):
        """Display chapter with sequence number."""
        result = []
        for chapter in self:
            name = f"Chapter {chapter.sequence}: {chapter.name}"
            result.append((chapter.id, name))
        return result
```

**Key Learning Points**:

1. **Ordering**: `_order = 'course_id, sequence, id'`
   - Groups by course, then sequence, then ID
   - Ensures consistent display order

2. **Cascade Delete**: `ondelete='cascade'`
   - When course deleted, chapters auto-delete
   - Maintains data integrity

3. **Computed Duration**: Sum of child lesson durations
   - `@api.depends('lesson_ids.duration_minutes')` watches child changes
   - Automatically updates when lessons change

### Step 2: Create Lesson Model

Lessons are the actual learning content.

**File**: `cloud_lms/models/lesson.py`

```python
# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class LmsLesson(models.Model):
    """
    Individual lessons containing various types of content.
    Can be video, document, text, or quiz.
    """
    _name = 'lms.lesson'
    _description = 'LMS Lesson'
    _order = 'chapter_id, sequence, id'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # ========== BASIC INFORMATION ==========
    name = fields.Char(
        string='Lesson Title',
        required=True,
        tracking=True,
        translate=True,
        help='Lesson name visible to students'
    )

    description = fields.Html(
        string='Lesson Description',
        sanitize=True,
        help='Detailed lesson content and instructions'
    )

    # ========== RELATIONSHIPS ==========
    chapter_id = fields.Many2one(
        'lms.chapter',
        string='Chapter',
        required=True,
        ondelete='cascade',
        tracking=True,
        help='Parent chapter'
    )

    course_id = fields.Many2one(
        'lms.course',
        string='Course',
        related='chapter_id.course_id',
        store=True,
        readonly=True,
        help='Course (from chapter)'
    )

    # ========== LESSON TYPE ==========
    lesson_type = fields.Selection([
        ('video', 'Video'),
        ('document', 'Document/PDF'),
        ('text', 'Text Content'),
        ('quiz', 'Quiz'),
        ('scorm', 'SCORM Package')
    ], string='Lesson Type', required=True, default='text', tracking=True,
       help='Type of content for this lesson')

    # ========== VIDEO CONTENT ==========
    video_url = fields.Char(
        string='Video URL',
        help='YouTube, Vimeo, or direct video URL'
    )

    video_type = fields.Selection([
        ('youtube', 'YouTube'),
        ('vimeo', 'Vimeo'),
        ('upload', 'Uploaded Video')
    ], string='Video Source', help='Video platform')

    video_file = fields.Binary(
        string='Video File',
        attachment=True,
        help='Upload video file (max 500MB recommended)'
    )

    video_filename = fields.Char(string='Video Filename')

    # ========== DOCUMENT CONTENT ==========
    document_file = fields.Binary(
        string='Document',
        attachment=True,
        help='Upload PDF, DOC, or other document'
    )

    document_filename = fields.Char(string='Document Filename')

    # ========== TEXT CONTENT ==========
    content_html = fields.Html(
        string='Text Content',
        sanitize=True,
        help='Rich text content for text-based lessons'
    )

    # ========== QUIZ REFERENCE ==========
    quiz_id = fields.Many2one(
        'lms.quiz',
        string='Quiz',
        ondelete='set null',
        help='Linked quiz for assessment'
    )

    # ========== SETTINGS ==========
    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Order within chapter'
    )

    duration_minutes = fields.Float(
        string='Duration (Minutes)',
        digits=(5, 2),
        help='Expected time to complete'
    )

    is_preview = fields.Boolean(
        string='Free Preview',
        default=False,
        help='Available to non-enrolled users'
    )

    is_mandatory = fields.Boolean(
        string='Mandatory',
        default=True,
        help='Required for course completion'
    )

    allow_download = fields.Boolean(
        string='Allow Download',
        default=False,
        help='Students can download content'
    )

    # ========== PROGRESS TRACKING ==========
    progress_ids = fields.One2many(
        'lms.lesson.progress',
        'lesson_id',
        string='Progress Records'
    )

    completion_count = fields.Integer(
        string='Completions',
        compute='_compute_completion_count',
        store=True,
        help='Number of students who completed'
    )

    # ========== METADATA ==========
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Uncheck to archive'
    )

    # ========== COMPUTED METHODS ==========

    @api.depends('progress_ids.state')
    def _compute_completion_count(self):
        """Count students who completed this lesson."""
        for lesson in self:
            lesson.completion_count = len(
                lesson.progress_ids.filtered(lambda p: p.state == 'completed')
            )

    # ========== CONSTRAINTS ==========

    _sql_constraints = [
        ('check_duration', 'check(duration_minutes >= 0)',
         'Duration cannot be negative!'),
    ]

    @api.constrains('lesson_type', 'video_url', 'video_file', 'document_file',
                    'content_html', 'quiz_id')
    def _check_content_requirements(self):
        """Ensure lesson has appropriate content for its type."""
        for lesson in self:
            if lesson.lesson_type == 'video':
                if not lesson.video_url and not lesson.video_file:
                    raise ValidationError(_(
                        'Video lessons must have either a video URL or uploaded video file!'
                    ))
            elif lesson.lesson_type == 'document':
                if not lesson.document_file:
                    raise ValidationError(_(
                        'Document lessons must have a document file uploaded!'
                    ))
            elif lesson.lesson_type == 'text':
                if not lesson.content_html:
                    raise ValidationError(_(
                        'Text lessons must have content!'
                    ))
            elif lesson.lesson_type == 'quiz':
                if not lesson.quiz_id:
                    raise ValidationError(_(
                        'Quiz lessons must be linked to a quiz!'
                    ))

    # ========== ONCHANGE METHODS ==========

    @api.onchange('lesson_type')
    def _onchange_lesson_type(self):
        """Clear content when changing lesson type."""
        if self.lesson_type == 'video':
            self.document_file = False
            self.content_html = False
            self.quiz_id = False
        elif self.lesson_type == 'document':
            self.video_url = False
            self.video_file = False
            self.content_html = False
            self.quiz_id = False
        elif self.lesson_type == 'text':
            self.video_url = False
            self.video_file = False
            self.document_file = False
            self.quiz_id = False
        elif self.lesson_type == 'quiz':
            self.video_url = False
            self.video_file = False
            self.document_file = False
            self.content_html = False

    # ========== DISPLAY ==========

    def name_get(self):
        """Display lesson with chapter context."""
        result = []
        for lesson in self:
            name = f"{lesson.chapter_id.name} - {lesson.name}"
            result.append((lesson.id, name))
        return result
```

**Key Learning Points**:

1. **Related Field**: `course_id = fields.Many2one(related='chapter_id.course_id')`
   - Access course directly from lesson
   - No need to go through chapter every time
   - `store=True` saves in database for faster queries

2. **Conditional Validation**: `@api.constrains()`
   - Validates content based on lesson type
   - Ensures data integrity
   - User-friendly error messages

3. **Onchange Method**: `@api.onchange('lesson_type')`
   - Clears irrelevant fields when type changes
   - Prevents confusion in UI
   - Runs before saving (client-side)

4. **Binary Fields**: For file uploads
   - `attachment=True` stores in `ir_attachment` table (efficient)
   - Always pair with filename field
   - Good for videos, PDFs, images

### Step 3: Update Model Imports

**File**: `cloud_lms/models/__init__.py`

```python
# -*- coding: utf-8 -*-
from . import course_category
from . import course
from . import course_tag
from . import chapter
from . import lesson
```

### Step 4: Create Chapter Views

**File**: `cloud_lms/views/chapter_view.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Chapter Tree View -->
    <record id="lms_chapter_view_tree" model="ir.ui.view">
        <field name="name">lms.chapter.view.tree</field>
        <field name="model">lms.chapter</field>
        <field name="arch" type="xml">
            <tree string="Chapters">
                <field name="sequence" widget="handle"/>
                <field name="name"/>
                <field name="course_id"/>
                <field name="lesson_count"/>
                <field name="duration_minutes" widget="float_time"/>
                <field name="is_locked"/>
                <field name="active" invisible="1"/>
            </tree>
        </field>
    </record>

    <!-- Chapter Form View -->
    <record id="lms_chapter_view_form" model="ir.ui.view">
        <field name="name">lms.chapter.view.form</field>
        <field name="model">lms.chapter</field>
        <field name="arch" type="xml">
            <form string="Chapter">
                <sheet>
                    <group>
                        <group>
                            <field name="name"/>
                            <field name="course_id"/>
                            <field name="sequence"/>
                        </group>
                        <group>
                            <field name="lesson_count"/>
                            <field name="duration_minutes" widget="float_time"/>
                            <field name="is_locked"/>
                            <field name="active"/>
                        </group>
                    </group>

                    <notebook>
                        <page string="Description">
                            <field name="description"/>
                        </page>

                        <page string="Lessons">
                            <field name="lesson_ids">
                                <tree editable="bottom">
                                    <field name="sequence" widget="handle"/>
                                    <field name="name"/>
                                    <field name="lesson_type"/>
                                    <field name="duration_minutes" widget="float_time"/>
                                    <field name="is_mandatory"/>
                                    <field name="is_preview"/>
                                </tree>
                            </field>
                        </page>
                    </notebook>
                </sheet>

                <!-- Chatter -->
                <div class="oe_chatter">
                    <field name="message_follower_ids"/>
                    <field name="message_ids"/>
                </div>
            </form>
        </field>
    </record>

    <!-- Chapter Action -->
    <record id="lms_chapter_action" model="ir.actions.act_window">
        <field name="name">Chapters</field>
        <field name="res_model">lms.chapter</field>
        <field name="view_mode">tree,form</field>
        <field name="help" type="html">
            <p class="o_view_nocontent_smiling_face">
                Create your first chapter
            </p>
        </field>
    </record>
</odoo>
```

### Step 5: Create Lesson Views

**File**: `cloud_lms/views/lesson_view.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Lesson Tree View -->
    <record id="lms_lesson_view_tree" model="ir.ui.view">
        <field name="name">lms.lesson.view.tree</field>
        <field name="model">lms.lesson</field>
        <field name="arch" type="xml">
            <tree string="Lessons">
                <field name="sequence" widget="handle"/>
                <field name="name"/>
                <field name="chapter_id"/>
                <field name="course_id"/>
                <field name="lesson_type"/>
                <field name="duration_minutes" widget="float_time"/>
                <field name="is_mandatory"/>
                <field name="is_preview"/>
                <field name="completion_count"/>
            </tree>
        </field>
    </record>

    <!-- Lesson Form View -->
    <record id="lms_lesson_view_form" model="ir.ui.view">
        <field name="name">lms.lesson.view.form</field>
        <field name="model">lms.lesson</field>
        <field name="arch" type="xml">
            <form string="Lesson">
                <sheet>
                    <group>
                        <group>
                            <field name="name"/>
                            <field name="chapter_id"/>
                            <field name="course_id"/>
                            <field name="lesson_type"/>
                        </group>
                        <group>
                            <field name="sequence"/>
                            <field name="duration_minutes" widget="float_time"/>
                            <field name="is_mandatory"/>
                            <field name="is_preview"/>
                            <field name="allow_download"/>
                            <field name="active"/>
                        </group>
                    </group>

                    <notebook>
                        <page string="Description">
                            <field name="description"/>
                        </page>

                        <!-- Video Content -->
                        <page string="Video" attrs="{'invisible': [('lesson_type', '!=', 'video')]}">
                            <group>
                                <field name="video_type"/>
                                <field name="video_url"
                                       attrs="{'invisible': [('video_type', '=', 'upload')]}"/>
                                <field name="video_file"
                                       attrs="{'invisible': [('video_type', '!=', 'upload')]}"/>
                                <field name="video_filename" invisible="1"/>
                            </group>
                        </page>

                        <!-- Document Content -->
                        <page string="Document" attrs="{'invisible': [('lesson_type', '!=', 'document')]}">
                            <group>
                                <field name="document_file"/>
                                <field name="document_filename" invisible="1"/>
                            </group>
                        </page>

                        <!-- Text Content -->
                        <page string="Text Content" attrs="{'invisible': [('lesson_type', '!=', 'text')]}">
                            <field name="content_html"/>
                        </page>

                        <!-- Quiz -->
                        <page string="Quiz" attrs="{'invisible': [('lesson_type', '!=', 'quiz')]}">
                            <group>
                                <field name="quiz_id"/>
                            </group>
                        </page>

                        <!-- Progress -->
                        <page string="Student Progress">
                            <field name="progress_ids">
                                <tree>
                                    <field name="student_id"/>
                                    <field name="state"/>
                                    <field name="progress_percentage" widget="progressbar"/>
                                    <field name="time_spent_minutes" widget="float_time"/>
                                    <field name="completion_date"/>
                                </tree>
                            </field>
                        </page>
                    </notebook>
                </sheet>

                <!-- Chatter -->
                <div class="oe_chatter">
                    <field name="message_follower_ids"/>
                    <field name="activity_ids"/>
                    <field name="message_ids"/>
                </div>
            </form>
        </field>
    </record>

    <!-- Lesson Search View -->
    <record id="lms_lesson_view_search" model="ir.ui.view">
        <field name="name">lms.lesson.view.search</field>
        <field name="model">lms.lesson</field>
        <field name="arch" type="xml">
            <search>
                <field name="name"/>
                <field name="chapter_id"/>
                <field name="course_id"/>

                <filter string="Video Lessons" name="video"
                        domain="[('lesson_type', '=', 'video')]"/>
                <filter string="Document Lessons" name="document"
                        domain="[('lesson_type', '=', 'document')]"/>
                <filter string="Text Lessons" name="text"
                        domain="[('lesson_type', '=', 'text')]"/>
                <filter string="Quizzes" name="quiz"
                        domain="[('lesson_type', '=', 'quiz')]"/>

                <separator/>
                <filter string="Mandatory" name="mandatory"
                        domain="[('is_mandatory', '=', True)]"/>
                <filter string="Preview" name="preview"
                        domain="[('is_preview', '=', True)]"/>

                <group expand="0" string="Group By">
                    <filter string="Course" name="group_course"
                            context="{'group_by': 'course_id'}"/>
                    <filter string="Chapter" name="group_chapter"
                            context="{'group_by': 'chapter_id'}"/>
                    <filter string="Type" name="group_type"
                            context="{'group_by': 'lesson_type'}"/>
                </group>
            </search>
        </field>
    </record>

    <!-- Lesson Action -->
    <record id="lms_lesson_action" model="ir.actions.act_window">
        <field name="name">Lessons</field>
        <field name="res_model">lms.lesson</field>
        <field name="view_mode">tree,form</field>
        <field name="help" type="html">
            <p class="o_view_nocontent_smiling_face">
                Create your first lesson
            </p>
        </field>
    </record>
</odoo>
```

### Step 6: Update Course Form View

Add chapters and lessons to course form.

**File**: `cloud_lms/views/course_view.xml`

Add this notebook page after the "Description" page:

```xml
<page string="Content">
    <field name="chapter_ids">
        <tree editable="bottom">
            <field name="sequence" widget="handle"/>
            <field name="name"/>
            <field name="lesson_count"/>
            <field name="duration_minutes" widget="float_time"/>
            <field name="is_locked"/>
        </tree>
    </field>
</page>
```

### Step 7: Update Manifest

**File**: `cloud_lms/__manifest__.py`

Update the `'data'` section:

```python
    'data': [
        # Data files
        'data/sequence.xml',

        # Views
        'views/course_view.xml',
        'views/chapter_view.xml',
        'views/lesson_view.xml',
        'views/menu.xml',
    ],
```

### Step 8: Create Menu Structure

**File**: `cloud_lms/views/menu.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <!-- Root Menu -->
    <menuitem id="menu_lms_root"
              name="LMS"
              web_icon="cloud_lms,static/description/icon.png"
              sequence="10"/>

    <!-- Courses Section -->
    <menuitem id="menu_lms_courses"
              name="Courses"
              parent="menu_lms_root"
              sequence="10"/>

    <menuitem id="menu_lms_course"
              name="Courses"
              parent="menu_lms_courses"
              action="lms_course_action"
              sequence="10"/>

    <menuitem id="menu_lms_category"
              name="Categories"
              parent="menu_lms_courses"
              action="lms_course_category_action"
              sequence="20"/>

    <menuitem id="menu_lms_chapter"
              name="Chapters"
              parent="menu_lms_courses"
              action="lms_chapter_action"
              sequence="30"/>

    <menuitem id="menu_lms_lesson"
              name="Lessons"
              parent="menu_lms_courses"
              action="lms_lesson_action"
              sequence="40"/>
</odoo>
```

---

## ✅ Validation Checklist

### Code Structure

```
☐ chapter.py created with all fields
☐ lesson.py created with all fields
☐ models/__init__.py updated
☐ chapter_view.xml created
☐ lesson_view.xml created
☐ menu.xml created
☐ __manifest__.py updated
```

### Testing Steps

1. **Upgrade Module**:
   - Apps → EduFlow LMS → Upgrade

2. **Test Chapter Creation**:

```python
# Odoo Python Shell
course = env['lms.course'].search([('code', '=', 'COURSE00001')], limit=1)

chapter = env['lms.chapter'].create({
    'name': 'Introduction to Python',
    'course_id': course.id,
    'description': 'Learn Python basics',
    'sequence': 1
})

print(chapter.name)
print(chapter.lesson_count)  # Should be 0
```

3. **Test Lesson Creation**:

```python
# Video lesson
lesson1 = env['lms.lesson'].create({
    'name': 'Python Installation',
    'chapter_id': chapter.id,
    'lesson_type': 'video',
    'video_url': 'https://www.youtube.com/watch?v=example',
    'video_type': 'youtube',
    'duration_minutes': 15.5,
    'sequence': 1
})

print(lesson1.course_id.name)  # Related field!

# Document lesson
lesson2 = env['lms.lesson'].create({
    'name': 'Python Cheat Sheet',
    'chapter_id': chapter.id,
    'lesson_type': 'document',
    'duration_minutes': 10,
    'sequence': 2
})

# Should fail without document_file
# Check constraint working!
```

4. **Test Computed Fields**:

```python
print(chapter.lesson_count)  # Should be 2
print(chapter.duration_minutes)  # Should be 25.5 (15.5 + 10)
```

5. **Test in UI**:
   - LMS menu appears
   - Can navigate to Courses, Chapters, Lessons
   - Create chapter with lessons inline
   - Widgets work (handle for sequence, float_time)
   - Conditional fields show/hide correctly

---

## 🐛 Common Issues

### Issue 1: "Model lms.lesson.progress doesn't exist"

**Cause**: Referenced in One2many but not created yet
**Solution**: Comment out progress_ids field for now, uncomment in Phase 7

### Issue 2: Constraint error when creating lesson

**Symptom**: "Video lessons must have either a video URL..."
**Solution**: This is expected! Constraints are working. Provide required content.

### Issue 3: Related field doesn't update

**Symptom**: `lesson.course_id` is empty
**Solution**: Add `store=True` to related field definition

### Issue 4: Files not uploading

**Symptom**: Binary field empty after upload
**Solution**: Check `attachment=True` parameter, verify max file size in Odoo config

---

## 📖 What You Learned

### Odoo Concepts

- ✅ Hierarchical model relationships
- ✅ Related fields for data access
- ✅ Selection fields with multiple options
- ✅ Binary fields for file uploads
- ✅ Conditional field visibility (`attrs`)
- ✅ Complex computed fields
- ✅ Constraint validation
- ✅ Onchange methods
- ✅ Widget usage (handle, float_time, progressbar)
- ✅ Notebook pages in forms
- ✅ Inline tree views (editable)
- ✅ Search views with filters and groups

### Real-World Skills

- Content organization structure
- File upload handling
- Type-based content switching
- Progress tracking foundation

---

## 🎯 Next Steps

**Phase 4: Security Setup** → `phase-04-security.md`

- Create user groups (Admin, Instructor, Student)
- Set up access rights
- Implement record rules
- Test permissions

---

**Need help?** → Review `learning/02-models-orm.md` for ORM concepts.
