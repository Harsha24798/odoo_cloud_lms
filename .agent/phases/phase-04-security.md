# Phase 4: Security Setup - Groups, Access Rights & Record Rules

**Duration**: 3 days  
**Complexity**: ⭐⭐⭐ Advanced  
**Prerequisites**: Phase 1-3 completed

---

## 🎯 Learning Objectives

By the end of this phase, you will:

- ✅ Understand Odoo's 3-layer security model
- ✅ Create security groups (roles) for different users
- ✅ Set up model access rights (CRUD permissions)
- ✅ Implement record rules (row-level security)
- ✅ Test security from different user perspectives
- ✅ Understand security best practices

---

## 📚 Concepts to Learn

### Odoo's 3-Layer Security Model

```
Layer 1: GROUPS (Roles)
├─ Define user roles (Admin, Instructor, Student)
├─ Organize users by capabilities
└─ Hierarchical (implied_ids)

Layer 2: ACCESS RIGHTS (Model Level)
├─ CRUD permissions per model per group
├─ Controls what models each group can access
└─ Defined in ir.model.access.csv

Layer 3: RECORD RULES (Row Level)
├─ Filter which specific records users can see
├─ Domain-based filtering
└─ Most granular security level
```

### Example: Instructor Access

```
Group: LMS Instructor
  ├─ Access Rights: Can CRUD lms.course
  └─ Record Rule: Only see courses where instructor_id = current user
```

Result: Instructors can manage courses, but only their own!

---

## 🛠️ Step-by-Step Implementation

### Step 1: Create Security Category

**File**: `cloud_lms/security/security.xml`

```xml
<?xml version="1.0" encoding="utf-8"?>
<odoo>
    <data noupdate="0">

        <!-- Security Category -->
        <record id="module_category_lms" model="ir.module.category">
            <field name="name">Learning Management System</field>
            <field name="description">Manage LMS users and permissions</field>
            <field name="sequence">50</field>
        </record>

        <!-- ========== SECURITY GROUPS ========== -->

        <!-- Student Group -->
        <record id="group_lms_student" model="res.groups">
            <field name="name">LMS Student</field>
            <field name="category_id" ref="module_category_lms"/>
            <field name="comment">Students can enroll in courses and access enrolled content</field>
        </record>

        <!-- Instructor Group -->
        <record id="group_lms_instructor" model="res.groups">
            <field name="name">LMS Instructor</field>
            <field name="category_id" ref="module_category_lms"/>
            <field name="implied_ids" eval="[(4, ref('group_lms_student'))]"/>
            <field name="comment">Instructors can create and manage their own courses</field>
        </record>

        <!-- Manager Group -->
        <record id="group_lms_manager" model="res.groups">
            <field name="name">LMS Manager</field>
            <field name="category_id" ref="module_category_lms"/>
            <field name="implied_ids" eval="[(4, ref('group_lms_instructor'))]"/>
            <field name="comment">Managers can manage all LMS content and users</field>
        </record>

        <!-- Admin Group -->
        <record id="group_lms_admin" model="res.groups">
            <field name="name">LMS Administrator</field>
            <field name="category_id" ref="module_category_lms"/>
            <field name="implied_ids" eval="[(4, ref('group_lms_manager')), (4, ref('base.group_system'))]"/>
            <field name="comment">Full access to all LMS features and settings</field>
        </record>

        <!-- ========== RECORD RULES ========== -->

        <!-- Course Record Rules -->

        <!-- Students: See only published courses OR enrolled courses -->
        <record id="lms_course_student_rule" model="ir.rule">
            <field name="name">Student: Published or Enrolled Courses</field>
            <field name="model_id" ref="model_lms_course"/>
            <field name="domain_force">[
                '|',
                    ('is_published', '=', True),
                    ('enrollment_ids.student_id', '=', user.id)
            ]</field>
            <field name="groups" eval="[(4, ref('group_lms_student'))]"/>
            <field name="perm_read" eval="True"/>
            <field name="perm_write" eval="False"/>
            <field name="perm_create" eval="False"/>
            <field name="perm_unlink" eval="False"/>
        </record>

        <!-- Instructors: See all published courses + own courses -->
        <record id="lms_course_instructor_rule" model="ir.rule">
            <field name="name">Instructor: Own Courses Only</field>
            <field name="model_id" ref="model_lms_course"/>
            <field name="domain_force">['|',
                ('instructor_id', '=', user.id),
                ('is_published', '=', True)
            ]</field>
            <field name="groups" eval="[(4, ref('group_lms_instructor'))]"/>
            <field name="perm_read" eval="True"/>
            <field name="perm_write" eval="True"/>
            <field name="perm_create" eval="True"/>
            <field name="perm_unlink" eval="True"/>
        </record>

        <!-- Managers: See all courses -->
        <record id="lms_course_manager_rule" model="ir.rule">
            <field name="name">Manager: All Courses</field>
            <field name="model_id" ref="model_lms_course"/>
            <field name="domain_force">[(1, '=', 1)]</field>
            <field name="groups" eval="[(4, ref('group_lms_manager'))]"/>
        </record>

        <!-- Chapter Record Rules -->

        <!-- Students: Chapters of enrolled/published courses -->
        <record id="lms_chapter_student_rule" model="ir.rule">
            <field name="name">Student: Chapters of Enrolled Courses</field>
            <field name="model_id" ref="model_lms_chapter"/>
            <field name="domain_force">[
                '|',
                    ('course_id.is_published', '=', True),
                    ('course_id.enrollment_ids.student_id', '=', user.id)
            ]</field>
            <field name="groups" eval="[(4, ref('group_lms_student'))]"/>
            <field name="perm_read" eval="True"/>
            <field name="perm_write" eval="False"/>
            <field name="perm_create" eval="False"/>
            <field name="perm_unlink" eval="False"/>
        </record>

        <!-- Instructors: Chapters of own courses -->
        <record id="lms_chapter_instructor_rule" model="ir.rule">
            <field name="name">Instructor: Chapters of Own Courses</field>
            <field name="model_id" ref="model_lms_chapter"/>
            <field name="domain_force">[('course_id.instructor_id', '=', user.id)]</field>
            <field name="groups" eval="[(4, ref('group_lms_instructor'))]"/>
            <field name="perm_read" eval="True"/>
            <field name="perm_write" eval="True"/>
            <field name="perm_create" eval="True"/>
            <field name="perm_unlink" eval="True"/>
        </record>

        <!-- Lesson Record Rules -->

        <!-- Students: Lessons of enrolled/published courses + preview lessons -->
        <record id="lms_lesson_student_rule" model="ir.rule">
            <field name="name">Student: Enrolled/Preview Lessons</field>
            <field name="model_id" ref="model_lms_lesson"/>
            <field name="domain_force">[
                '|',
                    ('is_preview', '=', True),
                    '|',
                        ('course_id.is_published', '=', True),
                        ('course_id.enrollment_ids.student_id', '=', user.id)
            ]</field>
            <field name="groups" eval="[(4, ref('group_lms_student'))]"/>
            <field name="perm_read" eval="True"/>
            <field name="perm_write" eval="False"/>
            <field name="perm_create" eval="False"/>
            <field name="perm_unlink" eval="False"/>
        </record>

        <!-- Instructors: Lessons of own courses -->
        <record id="lms_lesson_instructor_rule" model="ir.rule">
            <field name="name">Instructor: Lessons of Own Courses</field>
            <field name="model_id" ref="model_lms_lesson"/>
            <field name="domain_force">[('course_id.instructor_id', '=', user.id)]</field>
            <field name="groups" eval="[(4, ref('group_lms_instructor'))]"/>
            <field name="perm_read" eval="True"/>
            <field name="perm_write" eval="True"/>
            <field name="perm_create" eval="True"/>
            <field name="perm_unlink" eval="True"/>
        </record>

        <!-- Category: Everyone can read -->
        <record id="lms_category_all_rule" model="ir.rule">
            <field name="name">All: Read Categories</field>
            <field name="model_id" ref="model_lms_course_category"/>
            <field name="domain_force">[(1, '=', 1)]</field>
            <field name="groups" eval="[(4, ref('group_lms_student'))]"/>
            <field name="perm_read" eval="True"/>
            <field name="perm_write" eval="False"/>
            <field name="perm_create" eval="False"/>
            <field name="perm_unlink" eval="False"/>
        </record>

        <!-- Tag: Everyone can read -->
        <record id="lms_tag_all_rule" model="ir.rule">
            <field name="name">All: Read Tags</field>
            <field name="model_id" ref="model_lms_course_tag"/>
            <field name="domain_force">[(1, '=', 1)]</field>
            <field name="groups" eval="[(4, ref('group_lms_student'))]"/>
            <field name="perm_read" eval="True"/>
            <field name="perm_write" eval="False"/>
            <field name="perm_create" eval="False"/>
            <field name="perm_unlink" eval="False"/>
        </record>

    </data>
</odoo>
```

### Step 2: Create Access Rights CSV

**File**: `cloud_lms/security/ir.model.access.csv`

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_course_student,lms.course student,model_lms_course,group_lms_student,1,0,0,0
access_course_instructor,lms.course instructor,model_lms_course,group_lms_instructor,1,1,1,1
access_course_manager,lms.course manager,model_lms_course,group_lms_manager,1,1,1,1
access_course_admin,lms.course admin,model_lms_course,group_lms_admin,1,1,1,1
access_category_student,lms.course.category student,model_lms_course_category,group_lms_student,1,0,0,0
access_category_instructor,lms.course.category instructor,model_lms_course_category,group_lms_instructor,1,0,0,0
access_category_manager,lms.course.category manager,model_lms_course_category,group_lms_manager,1,1,1,1
access_category_admin,lms.course.category admin,model_lms_course_category,group_lms_admin,1,1,1,1
access_tag_student,lms.course.tag student,model_lms_course_tag,group_lms_student,1,0,0,0
access_tag_instructor,lms.course.tag instructor,model_lms_course_tag,group_lms_instructor,1,0,0,0
access_tag_manager,lms.course.tag manager,model_lms_course_tag,group_lms_manager,1,1,1,1
access_tag_admin,lms.course.tag admin,model_lms_course_tag,group_lms_admin,1,1,1,1
access_chapter_student,lms.chapter student,model_lms_chapter,group_lms_student,1,0,0,0
access_chapter_instructor,lms.chapter instructor,model_lms_chapter,group_lms_instructor,1,1,1,1
access_chapter_manager,lms.chapter manager,model_lms_chapter,group_lms_manager,1,1,1,1
access_chapter_admin,lms.chapter admin,model_lms_chapter,group_lms_admin,1,1,1,1
access_lesson_student,lms.lesson student,model_lms_lesson,group_lms_student,1,0,0,0
access_lesson_instructor,lms.lesson instructor,model_lms_lesson,group_lms_instructor,1,1,1,1
access_lesson_manager,lms.lesson manager,model_lms_lesson,group_lms_manager,1,1,1,1
access_lesson_admin,lms.lesson admin,model_lms_lesson,group_lms_admin,1,1,1,1
```

### Step 3: Update Manifest

**File**: `cloud_lms/__manifest__.py`

```python
    'data': [
        # Security files (MUST be first!)
        'security/security.xml',
        'security/ir.model.access.csv',

        # Data files
        'data/sequence.xml',

        # Views
        'views/course_view.xml',
        'views/chapter_view.xml',
        'views/lesson_view.xml',
        'views/menu.xml',
    ],
```

### Step 4: Add Security to Models

Update models to enforce business rules.

**File**: `cloud_lms/models/course.py`

Add these methods:

```python
    # ========== SECURITY METHODS ==========

    @api.model
    def create(self, vals):
        """Set current user as instructor if not specified."""
        if not vals.get('instructor_id'):
            vals['instructor_id'] = self.env.user.id
        return super(LmsCourse, self).create(vals)

    def write(self, vals):
        """Restrict editing published courses by non-owners."""
        if not self.env.user.has_group('cloud_lms.group_lms_manager'):
            for course in self:
                if course.instructor_id != self.env.user:
                    raise ValidationError(_(
                        'You can only edit your own courses!'
                    ))
        return super(LmsCourse, self).write(vals)

    def unlink(self):
        """Prevent deletion if course has enrollments."""
        for course in self:
            if course.enrollment_count > 0:
                raise ValidationError(_(
                    'Cannot delete course with enrollments! Archive it instead.'
                ))
        return super(LmsCourse, self).unlink()
```

---

## ✅ Validation Checklist

### Testing Security

1. **Create Test Users**:

```python
# As Admin user in Odoo Python Shell

# Create instructor user
instructor = env['res.users'].create({
    'name': 'Test Instructor',
    'login': 'instructor@test.com',
    'groups_id': [(6, 0, [
        env.ref('cloud_lms.group_lms_instructor').id,
        env.ref('base.group_user').id
    ])]
})

# Create student user
student = env['res.users'].create({
    'name': 'Test Student',
    'login': 'student@test.com',
    'groups_id': [(6, 0, [
        env.ref('cloud_lms.group_lms_student').id,
        env.ref('base.group_portal').id
    ])]
})
```

2. **Test Instructor Access**:
   - Login as instructor@test.com
   - Create a course (should work)
   - Should only see own courses in list
   - Cannot see other instructor's unpublished courses

3. **Test Student Access**:
   - Login as student@test.com
   - Cannot create courses
   - Can only see published courses
   - Cannot edit any courses

4. **Test Record Rules**:

```python
# As instructor user
my_courses = env['lms.course'].search([])
# Should only return courses where instructor_id = instructor

# As student user
visible_courses = env['lms.course'].search([])
# Should only return published courses
```

---

## 📖 What You Learned

- ✅ 3-layer security model (Groups, Access Rights, Record Rules)
- ✅ Creating security groups with hierarchy
- ✅ Setting CRUD permissions per model
- ✅ Implementing row-level security
- ✅ Domain expressions for filtering
- ✅ Security best practices
- ✅ Testing from different user perspectives

---

**Next**: Phase 5 - Advanced Views → `phase-05-advanced-views.md`
