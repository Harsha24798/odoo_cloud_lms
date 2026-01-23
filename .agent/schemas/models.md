# Database Schema - LMS Models

## Overview

This document defines all database models (tables) for the EduFlow LMS system following Odoo 17 conventions.

## Naming Convention

- **Model Names**: `lms.entity_name` (e.g., `lms.course`, `lms.lesson`)
- **Table Names**: Auto-generated as `lms_entity_name` (e.g., `lms_course`, `lms_lesson`)
- **Class Names**: PascalCase (e.g., `LmsCourse`, `LmsLesson`)

---

## 1. Core Content Models

### 1.1 lms.course

**Purpose**: Master table for all courses in the system

| Field Name                | Type      | Required | Description                      | Constraints               |
| ------------------------- | --------- | -------- | -------------------------------- | ------------------------- |
| `name`                    | Char      | Yes      | Course title                     | Max 200 chars             |
| `code`                    | Char      | Yes      | Unique course code               | Unique, auto-sequence     |
| `description`             | Html      | No       | Detailed course description      | Rich text                 |
| `short_description`       | Text      | No       | Brief summary for listing        | Max 500 chars             |
| `category_id`             | Many2one  | Yes      | Link to lms.course.category      | Required                  |
| `instructor_id`           | Many2one  | Yes      | Link to res.users                | Domain: instructor group  |
| `cover_image`             | Binary    | No       | Course thumbnail                 | Max 5MB                   |
| `level`                   | Selection | Yes      | Beginner/Intermediate/Advanced   | Default: beginner         |
| `duration_hours`          | Float     | No       | Estimated completion time        | Positive                  |
| `language`                | Selection | Yes      | Course language                  | Default: English          |
| `state`                   | Selection | Yes      | draft/published/archived         | Default: draft            |
| `is_published`            | Boolean   | Yes      | Published status                 | Default: False            |
| `publish_date`            | Datetime  | No       | When published                   | Auto-set on publish       |
| `rating_average`          | Float     | No       | Average rating (computed)        | Read-only                 |
| `rating_count`            | Integer   | No       | Number of ratings (computed)     | Read-only                 |
| `enrollment_count`        | Integer   | No       | Total enrollments (computed)     | Read-only                 |
| `student_count`           | Integer   | No       | Active students (computed)       | Read-only                 |
| `price`                   | Float     | No       | Course price (0 = free)          | Positive                  |
| `currency_id`             | Many2one  | No       | Link to res.currency             | Default: company currency |
| `has_certificate`         | Boolean   | Yes      | Issues certificate               | Default: True             |
| `certificate_template_id` | Many2one  | No       | Link to lms.certificate.template | Optional                  |
| `chapter_ids`             | One2many  | No       | lms.chapter (course_id)          | Cascade delete            |
| `enrollment_ids`          | One2many  | No       | lms.enrollment (course_id)       | Cascade delete            |
| `review_ids`              | One2many  | No       | lms.review (course_id)           | Cascade delete            |
| `prerequisite_ids`        | Many2many | No       | lms.course (self-relation)       | Cannot be self            |
| `tag_ids`                 | Many2many | No       | lms.course.tag                   | For filtering             |
| `sequence`                | Integer   | No       | Display order                    | Default: 10               |
| `active`                  | Boolean   | Yes      | Archive functionality            | Default: True             |

**Inherits**: `mail.thread`, `mail.activity.mixin` (for chatter)

**Constraints**:

- Unique: `code`
- Check: `price >= 0`
- Check: `duration_hours > 0`
- Check: Course cannot be its own prerequisite

**Indexes**:

- `code` (unique)
- `state`, `is_published` (for filtering)
- `category_id` (foreign key)

---

### 1.2 lms.course.category

**Purpose**: Organize courses into categories/subjects

| Field Name     | Type     | Required | Description                     |
| -------------- | -------- | -------- | ------------------------------- |
| `name`         | Char     | Yes      | Category name                   |
| `code`         | Char     | No       | Short code                      |
| `description`  | Text     | No       | Category description            |
| `parent_id`    | Many2one | No       | lms.course.category (hierarchy) |
| `child_ids`    | One2many | No       | lms.course.category (parent_id) |
| `course_ids`   | One2many | No       | lms.course (category_id)        |
| `course_count` | Integer  | No       | Count of courses (computed)     |
| `icon`         | Char     | No       | FontAwesome icon class          |
| `color`        | Integer  | No       | Color index for UI              |
| `sequence`     | Integer  | No       | Display order                   |
| `active`       | Boolean  | Yes      | Archive functionality           |

**Constraints**:

- Unique: `name`
- Check: Cannot be its own parent (circular)

---

### 1.3 lms.chapter

**Purpose**: Organize course content into chapters/modules

| Field Name         | Type     | Required | Description                  |
| ------------------ | -------- | -------- | ---------------------------- |
| `name`             | Char     | Yes      | Chapter title                |
| `description`      | Html     | No       | Chapter overview             |
| `course_id`        | Many2one | Yes      | Link to lms.course           |
| `sequence`         | Integer  | No       | Order in course              |
| `lesson_ids`       | One2many | No       | lms.lesson (chapter_id)      |
| `lesson_count`     | Integer  | No       | Number of lessons (computed) |
| `duration_minutes` | Float    | No       | Total duration (computed)    |
| `is_locked`        | Boolean  | No       | Requires previous completion |
| `active`           | Boolean  | Yes      | Archive functionality        |

**Ordering**: `course_id, sequence, id`

---

### 1.4 lms.lesson

**Purpose**: Individual learning units (videos, documents, quizzes)

| Field Name          | Type      | Required | Description                     |
| ------------------- | --------- | -------- | ------------------------------- |
| `name`              | Char      | Yes      | Lesson title                    |
| `description`       | Html      | No       | Lesson content/instructions     |
| `chapter_id`        | Many2one  | Yes      | Link to lms.chapter             |
| `course_id`         | Many2one  | Yes      | Link to lms.course (related)    |
| `lesson_type`       | Selection | Yes      | video/document/quiz/text/scorm  |
| `sequence`          | Integer   | No       | Order in chapter                |
| `duration_minutes`  | Float     | No       | Expected completion time        |
| `video_url`         | Char      | No       | YouTube/Vimeo URL               |
| `video_type`        | Selection | No       | youtube/vimeo/upload            |
| `video_file`        | Binary    | No       | Uploaded video file             |
| `document_file`     | Binary    | No       | PDF/document attachment         |
| `document_filename` | Char      | No       | Original filename               |
| `content_html`      | Html      | No       | Text-based lesson content       |
| `quiz_id`           | Many2one  | No       | Link to lms.quiz                |
| `is_preview`        | Boolean   | No       | Free preview for non-enrolled   |
| `is_mandatory`      | Boolean   | Yes      | Required for completion         |
| `allow_download`    | Boolean   | No       | Students can download           |
| `progress_ids`      | One2many  | No       | lms.lesson.progress (lesson_id) |
| `completion_count`  | Integer   | No       | Students completed (computed)   |
| `active`            | Boolean   | Yes      | Archive functionality           |

**Inherits**: `mail.thread` (for discussions)

**Constraints**:

- Check: `duration_minutes >= 0`
- Check: If type=video, must have video_url or video_file
- Check: If type=document, must have document_file
- Check: If type=quiz, must have quiz_id

**Ordering**: `chapter_id, sequence, id`

---

## 2. Enrollment & Progress Models

### 2.1 lms.enrollment

**Purpose**: Track student enrollments in courses

| Field Name            | Type      | Required | Description                            |
| --------------------- | --------- | -------- | -------------------------------------- |
| `name`                | Char      | Yes      | Enrollment number (auto)               |
| `student_id`          | Many2one  | Yes      | Link to res.users                      |
| `course_id`           | Many2one  | Yes      | Link to lms.course                     |
| `enrollment_date`     | Datetime  | Yes      | When enrolled                          |
| `start_date`          | Date      | No       | When started learning                  |
| `completion_date`     | Datetime  | No       | When completed                         |
| `expiry_date`         | Date      | No       | Access expiration                      |
| `state`               | Selection | Yes      | enrolled/in_progress/completed/expired |
| `progress_percentage` | Float     | No       | Completion % (computed)                |
| `time_spent_minutes`  | Float     | No       | Total time (computed)                  |
| `last_activity_date`  | Datetime  | No       | Last lesson access                     |
| `grade_percentage`    | Float     | No       | Overall grade (computed)               |
| `passed`              | Boolean   | No       | Passed course (computed)               |
| `certificate_id`      | Many2one  | No       | Link to lms.certificate                |
| `payment_id`          | Many2one  | No       | Link to payment record                 |
| `payment_status`      | Selection | No       | pending/paid/refunded                  |
| `enrolled_by_id`      | Many2one  | No       | Admin who enrolled                     |
| `lesson_progress_ids` | One2many  | No       | lms.lesson.progress (enrollment_id)    |
| `quiz_attempt_ids`    | One2many  | No       | lms.quiz.attempt (enrollment_id)       |
| `notes`               | Text      | No       | Student notes                          |
| `active`              | Boolean   | Yes      | Archive functionality                  |

**Inherits**: `mail.thread`, `mail.activity.mixin`

**Constraints**:

- Unique: `student_id, course_id` (one enrollment per student per course)
- Check: `progress_percentage >= 0 AND progress_percentage <= 100`
- Check: `enrollment_date <= completion_date`

**Indexes**:

- `student_id, course_id` (unique constraint)
- `state` (for filtering)

---

### 2.2 lms.lesson.progress

**Purpose**: Track individual lesson completion

| Field Name               | Type      | Required | Description                       |
| ------------------------ | --------- | -------- | --------------------------------- |
| `enrollment_id`          | Many2one  | Yes      | Link to lms.enrollment            |
| `student_id`             | Many2one  | Yes      | Link to res.users (related)       |
| `lesson_id`              | Many2one  | Yes      | Link to lms.lesson                |
| `course_id`              | Many2one  | Yes      | Link to lms.course (related)      |
| `state`                  | Selection | Yes      | not_started/in_progress/completed |
| `progress_percentage`    | Float     | No       | Video watch %                     |
| `time_spent_minutes`     | Float     | No       | Time on lesson                    |
| `first_access_date`      | Datetime  | No       | First opened                      |
| `last_access_date`       | Datetime  | No       | Last activity                     |
| `completion_date`        | Datetime  | No       | When marked complete              |
| `video_position_seconds` | Integer   | No       | Resume position                   |
| `is_bookmarked`          | Boolean   | No       | Student bookmark                  |
| `notes`                  | Text      | No       | Lesson notes                      |

**Constraints**:

- Unique: `enrollment_id, lesson_id`
- Check: `progress_percentage >= 0 AND progress_percentage <= 100`

---

## 3. Assessment Models

### 3.1 lms.quiz

**Purpose**: Quizzes and assessments

| Field Name            | Type      | Required | Description                 |
| --------------------- | --------- | -------- | --------------------------- |
| `name`                | Char      | Yes      | Quiz title                  |
| `description`         | Html      | No       | Instructions                |
| `course_id`           | Many2one  | No       | Link to lms.course          |
| `lesson_id`           | Many2one  | No       | Link to lms.lesson          |
| `quiz_type`           | Selection | Yes      | practice/graded/exam        |
| `time_limit_minutes`  | Integer   | No       | Time limit (0 = unlimited)  |
| `passing_score`       | Float     | No       | Minimum % to pass           |
| `max_attempts`        | Integer   | No       | Retry limit (0 = unlimited) |
| `show_answers`        | Boolean   | No       | Show correct answers after  |
| `randomize_questions` | Boolean   | No       | Shuffle question order      |
| `question_ids`        | One2many  | No       | lms.quiz.question (quiz_id) |
| `question_count`      | Integer   | No       | Total questions (computed)  |
| `total_points`        | Float     | No       | Sum of points (computed)    |
| `attempt_ids`         | One2many  | No       | lms.quiz.attempt (quiz_id)  |
| `average_score`       | Float     | No       | Average % (computed)        |
| `active`              | Boolean   | Yes      | Archive functionality       |

**Constraints**:

- Check: `time_limit_minutes >= 0`
- Check: `passing_score >= 0 AND passing_score <= 100`
- Check: `max_attempts >= 0`

---

### 3.2 lms.quiz.question

**Purpose**: Individual quiz questions

| Field Name       | Type      | Required | Description                     |
| ---------------- | --------- | -------- | ------------------------------- |
| `name`           | Text      | Yes      | Question text                   |
| `quiz_id`        | Many2one  | Yes      | Link to lms.quiz                |
| `question_type`  | Selection | Yes      | mcq/true_false/fill_blank/essay |
| `points`         | Float     | Yes      | Points for correct answer       |
| `sequence`       | Integer   | No       | Question order                  |
| `option_ids`     | One2many  | No       | lms.quiz.option (question_id)   |
| `correct_answer` | Text      | No       | For fill_blank/essay            |
| `explanation`    | Html      | No       | Explanation after answer        |
| `image`          | Binary    | No       | Question image                  |
| `active`         | Boolean   | Yes      | Archive functionality           |

**Ordering**: `quiz_id, sequence, id`

---

### 3.3 lms.quiz.option

**Purpose**: Multiple choice options

| Field Name    | Type     | Required | Description               |
| ------------- | -------- | -------- | ------------------------- |
| `name`        | Char     | Yes      | Option text               |
| `question_id` | Many2one | Yes      | Link to lms.quiz.question |
| `is_correct`  | Boolean  | No       | Correct answer flag       |
| `sequence`    | Integer  | No       | Display order             |

---

### 3.4 lms.quiz.attempt

**Purpose**: Student quiz submissions

| Field Name           | Type      | Required | Description                  |
| -------------------- | --------- | -------- | ---------------------------- |
| `name`               | Char      | Yes      | Attempt number (auto)        |
| `enrollment_id`      | Many2one  | Yes      | Link to lms.enrollment       |
| `student_id`         | Many2one  | Yes      | Link to res.users (related)  |
| `quiz_id`            | Many2one  | Yes      | Link to lms.quiz             |
| `start_time`         | Datetime  | Yes      | When started                 |
| `end_time`           | Datetime  | No       | When submitted               |
| `state`              | Selection | Yes      | in_progress/submitted/graded |
| `score_points`       | Float     | No       | Points earned                |
| `score_percentage`   | Float     | No       | Percentage score (computed)  |
| `passed`             | Boolean   | No       | Met passing score (computed) |
| `time_taken_minutes` | Float     | No       | Duration (computed)          |
| `answer_ids`         | One2many  | No       | lms.quiz.answer (attempt_id) |
| `graded_by_id`       | Many2one  | No       | Instructor who graded        |
| `graded_date`        | Datetime  | No       | When graded                  |
| `feedback`           | Text      | No       | Instructor feedback          |

**Constraints**:

- Check: `end_time >= start_time`
- Check: `score_percentage >= 0 AND score_percentage <= 100`

---

### 3.5 lms.quiz.answer

**Purpose**: Individual question answers

| Field Name            | Type      | Required | Description               |
| --------------------- | --------- | -------- | ------------------------- |
| `attempt_id`          | Many2one  | Yes      | Link to lms.quiz.attempt  |
| `question_id`         | Many2one  | Yes      | Link to lms.quiz.question |
| `selected_option_ids` | Many2many | No       | lms.quiz.option (for MCQ) |
| `text_answer`         | Text      | No       | For fill_blank/essay      |
| `is_correct`          | Boolean   | No       | Auto-graded result        |
| `points_earned`       | Float     | No       | Points awarded            |
| `instructor_comment`  | Text      | No       | Manual grading feedback   |

---

## 4. Certificate Models

### 4.1 lms.certificate

**Purpose**: Generated certificates for completions

| Field Name             | Type     | Required | Description                      |
| ---------------------- | -------- | -------- | -------------------------------- |
| `name`                 | Char     | Yes      | Certificate number (auto)        |
| `enrollment_id`        | Many2one | Yes      | Link to lms.enrollment           |
| `student_id`           | Many2one | Yes      | Link to res.users (related)      |
| `course_id`            | Many2one | Yes      | Link to lms.course (related)     |
| `template_id`          | Many2one | No       | Link to lms.certificate.template |
| `issue_date`           | Date     | Yes      | Date issued                      |
| `verification_code`    | Char     | Yes      | Unique verification code         |
| `certificate_file`     | Binary   | No       | PDF file                         |
| `certificate_filename` | Char     | No       | Filename                         |
| `grade_percentage`     | Float    | No       | Final grade                      |
| `is_verified`          | Boolean  | No       | Verification status              |
| `qr_code`              | Binary   | No       | QR code for verification         |

**Constraints**:

- Unique: `verification_code`
- Unique: `enrollment_id` (one cert per enrollment)

---

### 4.2 lms.certificate.template

**Purpose**: Certificate design templates

| Field Name         | Type     | Required | Description               |
| ------------------ | -------- | -------- | ------------------------- |
| `name`             | Char     | Yes      | Template name             |
| `description`      | Text     | No       | Template description      |
| `qweb_template_id` | Many2one | No       | Link to ir.ui.view        |
| `background_image` | Binary   | No       | Background image          |
| `signature_ids`    | One2many | No       | lms.certificate.signature |
| `is_default`       | Boolean  | No       | Default template          |
| `active`           | Boolean  | Yes      | Archive functionality     |

---

## 5. Communication Models

### 5.1 lms.review

**Purpose**: Course reviews and ratings

| Field Name             | Type     | Required | Description            |
| ---------------------- | -------- | -------- | ---------------------- |
| `course_id`            | Many2one | Yes      | Link to lms.course     |
| `student_id`           | Many2one | Yes      | Link to res.users      |
| `enrollment_id`        | Many2one | No       | Link to lms.enrollment |
| `rating`               | Integer  | Yes      | 1-5 stars              |
| `title`                | Char     | No       | Review headline        |
| `comment`              | Text     | No       | Review text            |
| `review_date`          | Datetime | Yes      | When posted            |
| `is_verified_purchase` | Boolean  | No       | Completed course       |
| `helpful_count`        | Integer  | No       | Helpful votes          |
| `active`               | Boolean  | Yes      | Archive/moderate       |

**Inherits**: `mail.thread`

**Constraints**:

- Unique: `course_id, student_id`
- Check: `rating >= 1 AND rating <= 5`

---

### 5.2 lms.announcement

**Purpose**: Course announcements

| Field Name        | Type     | Required | Description           |
| ----------------- | -------- | -------- | --------------------- |
| `name`            | Char     | Yes      | Announcement title    |
| `course_id`       | Many2one | Yes      | Link to lms.course    |
| `instructor_id`   | Many2one | Yes      | Link to res.users     |
| `content`         | Html     | Yes      | Announcement content  |
| `publish_date`    | Datetime | Yes      | When published        |
| `is_published`    | Boolean  | Yes      | Published status      |
| `notify_students` | Boolean  | No       | Send email            |
| `active`          | Boolean  | Yes      | Archive functionality |

**Inherits**: `mail.thread`

---

### 5.3 lms.discussion

**Purpose**: Course discussion forums

| Field Name    | Type     | Required | Description        |
| ------------- | -------- | -------- | ------------------ |
| `name`        | Char     | Yes      | Discussion topic   |
| `course_id`   | Many2one | Yes      | Link to lms.course |
| `lesson_id`   | Many2one | No       | Link to lms.lesson |
| `author_id`   | Many2one | Yes      | Link to res.users  |
| `content`     | Html     | Yes      | Post content       |
| `post_date`   | Datetime | Yes      | When posted        |
| `is_pinned`   | Boolean  | No       | Pin to top         |
| `reply_count` | Integer  | No       | Count (computed)   |
| `view_count`  | Integer  | No       | View count         |
| `active`      | Boolean  | Yes      | Archive/moderate   |

**Inherits**: `mail.thread`

---

## 6. Supporting Models

### 6.1 lms.course.tag

**Purpose**: Tags for course filtering

| Field Name   | Type      | Required | Description |
| ------------ | --------- | -------- | ----------- |
| `name`       | Char      | Yes      | Tag name    |
| `color`      | Integer   | No       | Color index |
| `course_ids` | Many2many | No       | lms.course  |

---

### 6.2 lms.instructor.profile

**Purpose**: Extended instructor information

| Field Name       | Type     | Required | Description           |
| ---------------- | -------- | -------- | --------------------- |
| `user_id`        | Many2one | Yes      | Link to res.users     |
| `bio`            | Html     | No       | Biography             |
| `specialization` | Char     | No       | Areas of expertise    |
| `profile_image`  | Binary   | No       | Profile photo         |
| `total_courses`  | Integer  | No       | Count (computed)      |
| `total_students` | Integer  | No       | Count (computed)      |
| `average_rating` | Float    | No       | Avg rating (computed) |
| `linkedin_url`   | Char     | No       | LinkedIn profile      |
| `twitter_url`    | Char     | No       | Twitter handle        |
| `website_url`    | Char     | No       | Personal website      |

---

## 7. Analytics Models

### 7.1 lms.course.analytics

**Purpose**: Course performance metrics

| Field Name         | Type      | Required | Description          |
| ------------------ | --------- | -------- | -------------------- |
| `course_id`        | Many2one  | Yes      | Link to lms.course   |
| `period`           | Selection | Yes      | daily/weekly/monthly |
| `date`             | Date      | Yes      | Period date          |
| `enrollment_count` | Integer   | No       | New enrollments      |
| `completion_count` | Integer   | No       | Completions          |
| `revenue`          | Float     | No       | Revenue earned       |
| `average_rating`   | Float     | No       | Avg rating           |
| `dropout_count`    | Integer   | No       | Students who stopped |

---

## Summary Statistics

| Category      | Models        | Key Relationships                          |
| ------------- | ------------- | ------------------------------------------ |
| Core Content  | 4             | Course → Chapter → Lesson                  |
| Enrollment    | 2             | Student ← Enrollment → Course              |
| Assessment    | 5             | Quiz → Question → Option → Answer          |
| Certification | 2             | Enrollment → Certificate                   |
| Communication | 3             | Course → Reviews/Announcements/Discussions |
| Supporting    | 3             | Tags, Profiles, Analytics                  |
| **TOTAL**     | **19 models** | **Complex many-to-many relationships**     |

---

**Next**: See `relationships.md` for detailed relationship diagrams and foreign key references.
