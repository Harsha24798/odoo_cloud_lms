# LMS Database Relationships

## Entity Relationship Overview

This document maps all relationships between LMS models, showing how data flows through the system.

---

## 1. Core Content Hierarchy

```
lms.course.category (Parent-Child)
    ├── child_ids → lms.course.category [One2many]
    └── parent_id → lms.course.category [Many2one]

lms.course (Master Entity)
    ├── category_id → lms.course.category [Many2one] ⚠️ Required
    ├── instructor_id → res.users [Many2one] ⚠️ Required
    ├── chapter_ids → lms.chapter [One2many, cascade]
    ├── enrollment_ids → lms.enrollment [One2many, cascade]
    ├── review_ids → lms.review [One2many]
    ├── prerequisite_ids → lms.course [Many2many, self-relation]
    ├── tag_ids → lms.course.tag [Many2many]
    └── certificate_template_id → lms.certificate.template [Many2one]

lms.chapter
    ├── course_id → lms.course [Many2one] ⚠️ Required
    └── lesson_ids → lms.lesson [One2many, cascade]

lms.lesson
    ├── chapter_id → lms.chapter [Many2one] ⚠️ Required
    ├── course_id → lms.course [Many2one, related='chapter_id.course_id']
    ├── quiz_id → lms.quiz [Many2one] (if lesson_type='quiz')
    └── progress_ids → lms.lesson.progress [One2many]
```

**Key Points**:

- **Cascade Delete**: Deleting a course deletes all chapters, lessons, enrollments
- **Related Fields**: Lesson has direct access to course via chapter
- **Hierarchy**: Category → Course → Chapter → Lesson (3 levels deep)

---

## 2. Enrollment & Student Journey

```
lms.enrollment (Central Hub)
    ├── student_id → res.users [Many2one] ⚠️ Required
    ├── course_id → lms.course [Many2one] ⚠️ Required
    ├── certificate_id → lms.certificate [Many2one]
    ├── payment_id → account.payment [Many2one]
    ├── enrolled_by_id → res.users [Many2one]
    ├── lesson_progress_ids → lms.lesson.progress [One2many, cascade]
    └── quiz_attempt_ids → lms.quiz.attempt [One2many, cascade]

lms.lesson.progress
    ├── enrollment_id → lms.enrollment [Many2one] ⚠️ Required
    ├── lesson_id → lms.lesson [Many2one] ⚠️ Required
    ├── student_id → res.users [Many2one, related='enrollment_id.student_id']
    └── course_id → lms.course [Many2one, related='enrollment_id.course_id']
```

**Unique Constraint**: One enrollment per student per course

```python
_sql_constraints = [
    ('unique_enrollment', 'unique(student_id, course_id)',
     'Student already enrolled in this course!')
]
```

---

## 3. Assessment & Quiz System

```
lms.quiz (Quiz Container)
    ├── course_id → lms.course [Many2one]
    ├── lesson_id → lms.lesson [Many2one]
    ├── question_ids → lms.quiz.question [One2many, cascade]
    └── attempt_ids → lms.quiz.attempt [One2many]

lms.quiz.question
    ├── quiz_id → lms.quiz [Many2one] ⚠️ Required
    ├── option_ids → lms.quiz.option [One2many, cascade]
    └── correct_answer → Text (for non-MCQ types)

lms.quiz.option
    ├── question_id → lms.quiz.question [Many2one] ⚠️ Required
    └── is_correct → Boolean (marks correct option)

lms.quiz.attempt (Student Submission)
    ├── enrollment_id → lms.enrollment [Many2one] ⚠️ Required
    ├── student_id → res.users [Many2one, related='enrollment_id.student_id']
    ├── quiz_id → lms.quiz [Many2one] ⚠️ Required
    ├── answer_ids → lms.quiz.answer [One2many, cascade]
    └── graded_by_id → res.users [Many2one] (for manual grading)

lms.quiz.answer
    ├── attempt_id → lms.quiz.attempt [Many2one] ⚠️ Required
    ├── question_id → lms.quiz.question [Many2one] ⚠️ Required
    ├── selected_option_ids → lms.quiz.option [Many2many] (for MCQ)
    └── text_answer → Text (for fill-blank/essay)
```

**Quiz Flow**:

1. Instructor creates Quiz with Questions and Options
2. Student starts Attempt (creates lms.quiz.attempt)
3. For each question, creates lms.quiz.answer
4. Auto-grade MCQ, manual grade essays
5. Calculate final score and update enrollment

---

## 4. Certification System

```
lms.certificate (Issued Certificates)
    ├── enrollment_id → lms.enrollment [Many2one] ⚠️ Required, Unique
    ├── student_id → res.users [Many2one, related='enrollment_id.student_id']
    ├── course_id → lms.course [Many2one, related='enrollment_id.course_id']
    └── template_id → lms.certificate.template [Many2one]

lms.certificate.template
    ├── qweb_template_id → ir.ui.view [Many2one]
    ├── signature_ids → lms.certificate.signature [One2many]
    └── background_image → Binary

lms.certificate.signature
    ├── template_id → lms.certificate.template [Many2one]
    ├── signatory_id → res.users [Many2one]
    ├── signature_image → Binary
    └── title → Char (e.g., "Director", "Dean")
```

**Certificate Generation Trigger**:

```python
# When enrollment.state → 'completed' AND enrollment.passed == True
if enrollment.course_id.has_certificate:
    certificate = self.env['lms.certificate'].create({...})
```

---

## 5. Communication & Engagement

```
lms.review (Course Ratings)
    ├── course_id → lms.course [Many2one] ⚠️ Required
    ├── student_id → res.users [Many2one] ⚠️ Required
    └── enrollment_id → lms.enrollment [Many2one]

lms.announcement (Course Updates)
    ├── course_id → lms.course [Many2one] ⚠️ Required
    └── instructor_id → res.users [Many2one] ⚠️ Required

lms.discussion (Forums)
    ├── course_id → lms.course [Many2one] ⚠️ Required
    ├── lesson_id → lms.lesson [Many2one] (optional, lesson-specific)
    └── author_id → res.users [Many2one] ⚠️ Required

All inherit: mail.thread (for comments/replies)
```

---

## 6. Odoo Standard Model Integrations

### User Management (res.users)

```
res.users
    ├── is_instructor → Boolean (added field)
    ├── is_student → Boolean (computed: has enrollments)
    ├── instructor_profile_id → lms.instructor.profile [One2one]
    ├── student_enrollment_ids → lms.enrollment [One2many]
    └── taught_course_ids → lms.course [One2many, inverse='instructor_id']
```

### Payment Integration (account.payment)

```
lms.enrollment.payment_id → account.payment
    - Links to Odoo Accounting for payment tracking
    - Used for paid courses
```

### Company/Currency (res.company, res.currency)

```
lms.course.currency_id → res.currency
    - Multi-currency support for course pricing
```

---

## 7. Many2many Relationships

### Course Prerequisites

```python
# In lms.course
prerequisite_ids = fields.Many2many(
    'lms.course',
    'lms_course_prerequisite_rel',  # Relation table
    'course_id',                     # Column 1
    'prerequisite_id',               # Column 2
    string='Prerequisites'
)
```

**SQL Table**: `lms_course_prerequisite_rel`

- `course_id` (FK to lms_course)
- `prerequisite_id` (FK to lms_course)

### Course Tags

```python
# In lms.course
tag_ids = fields.Many2many(
    'lms.course.tag',
    'lms_course_tag_rel',
    'course_id',
    'tag_id',
    string='Tags'
)
```

### Quiz Answer Options (MCQ)

```python
# In lms.quiz.answer
selected_option_ids = fields.Many2many(
    'lms.quiz.option',
    'lms_answer_option_rel',
    'answer_id',
    'option_id',
    string='Selected Options'
)
```

---

## 8. Computed & Related Fields

### Course Computed Fields

```python
# lms.course
rating_average = fields.Float(compute='_compute_rating')
enrollment_count = fields.Integer(compute='_compute_enrollment_count')
student_count = fields.Integer(compute='_compute_student_count')

@api.depends('review_ids.rating')
def _compute_rating(self):
    for course in self:
        if course.review_ids:
            course.rating_average = sum(course.review_ids.mapped('rating')) / len(course.review_ids)
```

### Enrollment Progress

```python
# lms.enrollment
progress_percentage = fields.Float(compute='_compute_progress')

@api.depends('lesson_progress_ids.state')
def _compute_progress(self):
    for enrollment in self:
        total_lessons = len(enrollment.course_id.chapter_ids.lesson_ids.filtered('is_mandatory'))
        completed_lessons = len(enrollment.lesson_progress_ids.filtered(lambda p: p.state == 'completed'))
        enrollment.progress_percentage = (completed_lessons / total_lessons * 100) if total_lessons else 0
```

### Related Fields (Shortcuts)

```python
# lms.lesson
course_id = fields.Many2one('lms.course', related='chapter_id.course_id', store=True)

# lms.certificate
student_id = fields.Many2one('res.users', related='enrollment_id.student_id', store=True)
```

---

## 9. Relationship Cardinalities

| Relationship                 | Type      | Cardinality | Example                                      |
| ---------------------------- | --------- | ----------- | -------------------------------------------- |
| Course → Chapters            | One2many  | 1:N         | 1 course has many chapters                   |
| Chapter → Lessons            | One2many  | 1:N         | 1 chapter has many lessons                   |
| Course → Enrollments         | One2many  | 1:N         | 1 course has many students                   |
| Student → Enrollments        | One2many  | 1:N         | 1 student has many enrollments               |
| Enrollment → Lesson Progress | One2many  | 1:N         | 1 enrollment tracks many lessons             |
| Quiz → Questions             | One2many  | 1:N         | 1 quiz has many questions                    |
| Question → Options           | One2many  | 1:4+        | 1 question has 2-6 options                   |
| Attempt → Answers            | One2many  | 1:N         | 1 attempt has N answers (N = question count) |
| Enrollment → Certificate     | One2one   | 1:1         | 1 enrollment gets 1 certificate              |
| Course → Tags                | Many2many | N:M         | Courses can have multiple tags               |
| Course → Prerequisites       | Many2many | N:M         | Courses can require multiple courses         |

---

## 10. Critical Constraints

### Unique Constraints

```sql
-- One enrollment per student per course
ALTER TABLE lms_enrollment
ADD CONSTRAINT unique_student_course
UNIQUE (student_id, course_id);

-- One certificate per enrollment
ALTER TABLE lms_certificate
ADD CONSTRAINT unique_enrollment_cert
UNIQUE (enrollment_id);

-- Unique verification codes
ALTER TABLE lms_certificate
ADD CONSTRAINT unique_verification_code
UNIQUE (verification_code);

-- One review per student per course
ALTER TABLE lms_review
ADD CONSTRAINT unique_student_review
UNIQUE (student_id, course_id);
```

### Check Constraints

```sql
-- Course pricing
ALTER TABLE lms_course
ADD CONSTRAINT check_price
CHECK (price >= 0);

-- Rating range
ALTER TABLE lms_review
ADD CONSTRAINT check_rating
CHECK (rating >= 1 AND rating <= 5);

-- Progress percentage
ALTER TABLE lms_enrollment
ADD CONSTRAINT check_progress
CHECK (progress_percentage >= 0 AND progress_percentage <= 100);

-- Quiz passing score
ALTER TABLE lms_quiz
ADD CONSTRAINT check_passing_score
CHECK (passing_score >= 0 AND passing_score <= 100);
```

### Foreign Key Cascade Rules

| Parent Model   | Child Model         | On Delete Rule | Reason                                  |
| -------------- | ------------------- | -------------- | --------------------------------------- |
| lms.course     | lms.chapter         | CASCADE        | Remove all content when course deleted  |
| lms.chapter    | lms.lesson          | CASCADE        | Remove lessons when chapter deleted     |
| lms.course     | lms.enrollment      | CASCADE        | Remove enrollments when course deleted  |
| lms.enrollment | lms.lesson.progress | CASCADE        | Remove progress when enrollment deleted |
| lms.enrollment | lms.quiz.attempt    | CASCADE        | Remove attempts when enrollment deleted |
| lms.quiz       | lms.quiz.question   | CASCADE        | Remove questions when quiz deleted      |
| res.users      | lms.enrollment      | RESTRICT       | Cannot delete user with enrollments     |
| res.users      | lms.course          | RESTRICT       | Cannot delete instructor with courses   |

---

## 11. Access Pattern Optimization

### Indexes Required

```sql
-- Frequently queried fields
CREATE INDEX idx_enrollment_student ON lms_enrollment(student_id);
CREATE INDEX idx_enrollment_course ON lms_enrollment(course_id);
CREATE INDEX idx_enrollment_state ON lms_enrollment(state);
CREATE INDEX idx_course_state ON lms_course(state, is_published);
CREATE INDEX idx_lesson_chapter ON lms_lesson(chapter_id);
CREATE INDEX idx_progress_enrollment ON lms_lesson_progress(enrollment_id);
CREATE INDEX idx_attempt_student ON lms_quiz_attempt(student_id, quiz_id);

-- Composite indexes for common queries
CREATE INDEX idx_course_category_published ON lms_course(category_id, is_published, state);
```

---

## 12. Data Flow Examples

### Student Enrollment Flow

```
1. Student browses course → lms.course
2. Clicks "Enroll" → creates lms.enrollment (state='enrolled')
3. Starts first lesson → creates lms.lesson.progress (state='in_progress')
4. Completes lesson → updates lms.lesson.progress (state='completed')
5. Takes quiz → creates lms.quiz.attempt
6. Answers questions → creates lms.quiz.answer records
7. Completes all lessons → enrollment.state = 'completed'
8. System generates → lms.certificate
```

### Instructor Course Creation Flow

```
1. Instructor creates course → lms.course (state='draft')
2. Adds chapters → lms.chapter records
3. Adds lessons to chapters → lms.lesson records
4. Creates quiz → lms.quiz
5. Adds questions → lms.quiz.question + lms.quiz.option
6. Links quiz to lesson → lesson.quiz_id
7. Publishes course → course.state = 'published', is_published = True
8. Students can now enroll
```

---

## Visual ERD (Text Format)

```
┌─────────────────┐         ┌──────────────┐         ┌─────────────┐
│  lms.course     │1──────N│ lms.chapter  │1──────N│ lms.lesson  │
│  (Master)       │         │              │         │             │
└────────┬────────┘         └──────────────┘         └──────┬──────┘
         │                                                    │
         │1                                                   │
         │                                                    │1
         │N                                                   │
         │                                                    │N
┌────────┴────────┐                                  ┌───────┴────────┐
│ lms.enrollment  │N────────────────────────────────1│ lms.lesson     │
│                 │                                   │ .progress      │
└────────┬────────┘                                  └────────────────┘
         │1
         │
         │1
┌────────┴────────┐         ┌──────────────┐
│ lms.certificate │1──────N│ lms.quiz     │
│                 │         │ .attempt     │
└─────────────────┘         └──────┬───────┘
                                   │1
                                   │
                                   │N
                           ┌───────┴───────┐
                           │ lms.quiz      │
                           │ .answer       │
                           └───────────────┘
```

---

**Next Steps**:

1. Review field types in `field-reference.md`
2. See implementation in `phases/phase-02-basic-models.md`
3. Study security relationships in `architecture/security-architecture.md`
