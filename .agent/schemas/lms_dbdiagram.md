# EduFlow LMS – Database Schema (dbdiagram)

This document contains the **complete database schema** for the EduFlow LMS system  
formatted for **dbdiagram.io SQL import**, all in **one place**.

---

## How to use

1. Open **https://dbdiagram.io**
2. Click **Import**
3. Choose **SQL**
4. Paste the SQL from the code block below
5. Done 🎉

---

## Full dbdiagram SQL Schema

```sql
/* =========================
   EDUFLOW LMS – DBDIAGRAM SQL
   ========================= */

/* ---------- CORE CONTENT ---------- */

Table lms_course {
  id BIGSERIAL [pk]
  name VARCHAR(200) [not null]
  code VARCHAR(100) [not null, unique]
  description TEXT
  short_description TEXT
  category_id BIGINT [not null]
  instructor_id BIGINT [not null]
  cover_image BYTEA
  level VARCHAR(20)
  duration_hours FLOAT
  language VARCHAR(50)
  state VARCHAR(20)
  is_published BOOLEAN
  publish_date TIMESTAMP
  rating_average FLOAT
  rating_count INT
  enrollment_count INT
  student_count INT
  price FLOAT
  currency_id BIGINT
  has_certificate BOOLEAN
  certificate_template_id BIGINT
  sequence INT
  active BOOLEAN
}

Table lms_course_category {
  id BIGSERIAL [pk]
  name VARCHAR(200) [not null, unique]
  code VARCHAR(50)
  description TEXT
  parent_id BIGINT
  icon VARCHAR(100)
  color INT
  sequence INT
  active BOOLEAN
}

Table lms_chapter {
  id BIGSERIAL [pk]
  name VARCHAR(200) [not null]
  description TEXT
  course_id BIGINT [not null]
  sequence INT
  lesson_count INT
  duration_minutes FLOAT
  is_locked BOOLEAN
  active BOOLEAN
}

Table lms_lesson {
  id BIGSERIAL [pk]
  name VARCHAR(200) [not null]
  description TEXT
  chapter_id BIGINT [not null]
  course_id BIGINT [not null]
  lesson_type VARCHAR(20)
  sequence INT
  duration_minutes FLOAT
  video_url TEXT
  video_type VARCHAR(20)
  video_file BYTEA
  document_file BYTEA
  document_filename VARCHAR(255)
  content_html TEXT
  quiz_id BIGINT
  is_preview BOOLEAN
  is_mandatory BOOLEAN
  allow_download BOOLEAN
  completion_count INT
  active BOOLEAN
}

/* ---------- ENROLLMENT & PROGRESS ---------- */

Table lms_enrollment {
  id BIGSERIAL [pk]
  name VARCHAR(100)
  student_id BIGINT [not null]
  course_id BIGINT [not null]
  enrollment_date TIMESTAMP
  start_date DATE
  completion_date TIMESTAMP
  expiry_date DATE
  state VARCHAR(20)
  progress_percentage FLOAT
  time_spent_minutes FLOAT
  last_activity_date TIMESTAMP
  grade_percentage FLOAT
  passed BOOLEAN
  certificate_id BIGINT
  payment_id BIGINT
  payment_status VARCHAR(20)
  enrolled_by_id BIGINT
  notes TEXT
  active BOOLEAN

  indexes {
    (student_id, course_id) [unique]
  }
}

Table lms_lesson_progress {
  id BIGSERIAL [pk]
  enrollment_id BIGINT [not null]
  student_id BIGINT [not null]
  lesson_id BIGINT [not null]
  course_id BIGINT [not null]
  state VARCHAR(20)
  progress_percentage FLOAT
  time_spent_minutes FLOAT
  first_access_date TIMESTAMP
  last_access_date TIMESTAMP
  completion_date TIMESTAMP
  video_position_seconds INT
  is_bookmarked BOOLEAN
  notes TEXT

  indexes {
    (enrollment_id, lesson_id) [unique]
  }
}

/* ---------- ASSESSMENTS ---------- */

Table lms_quiz {
  id BIGSERIAL [pk]
  name VARCHAR(200) [not null]
  description TEXT
  course_id BIGINT
  lesson_id BIGINT
  quiz_type VARCHAR(20)
  time_limit_minutes INT
  passing_score FLOAT
  max_attempts INT
  show_answers BOOLEAN
  randomize_questions BOOLEAN
  question_count INT
  total_points FLOAT
  average_score FLOAT
  active BOOLEAN
}

Table lms_quiz_question {
  id BIGSERIAL [pk]
  name TEXT [not null]
  quiz_id BIGINT [not null]
  question_type VARCHAR(20)
  points FLOAT
  sequence INT
  correct_answer TEXT
  explanation TEXT
  image BYTEA
  active BOOLEAN
}

Table lms_quiz_option {
  id BIGSERIAL [pk]
  name VARCHAR(255)
  question_id BIGINT [not null]
  is_correct BOOLEAN
  sequence INT
}

Table lms_quiz_attempt {
  id BIGSERIAL [pk]
  name VARCHAR(100)
  enrollment_id BIGINT [not null]
  student_id BIGINT [not null]
  quiz_id BIGINT [not null]
  start_time TIMESTAMP
  end_time TIMESTAMP
  state VARCHAR(20)
  score_points FLOAT
  score_percentage FLOAT
  passed BOOLEAN
  time_taken_minutes FLOAT
  graded_by_id BIGINT
  graded_date TIMESTAMP
  feedback TEXT
}

Table lms_quiz_answer {
  id BIGSERIAL [pk]
  attempt_id BIGINT [not null]
  question_id BIGINT [not null]
  text_answer TEXT
  is_correct BOOLEAN
  points_earned FLOAT
  instructor_comment TEXT
}

/* ---------- CERTIFICATES ---------- */

Table lms_certificate {
  id BIGSERIAL [pk]
  name VARCHAR(100)
  enrollment_id BIGINT [not null, unique]
  student_id BIGINT [not null]
  course_id BIGINT [not null]
  template_id BIGINT
  issue_date DATE
  verification_code VARCHAR(100) [unique]
  certificate_file BYTEA
  certificate_filename VARCHAR(255)
  grade_percentage FLOAT
  is_verified BOOLEAN
  qr_code BYTEA
}

Table lms_certificate_template {
  id BIGSERIAL [pk]
  name VARCHAR(200)
  description TEXT
  qweb_template_id BIGINT
  background_image BYTEA
  is_default BOOLEAN
  active BOOLEAN
}

/* ---------- COMMUNICATION ---------- */

Table lms_review {
  id BIGSERIAL [pk]
  course_id BIGINT [not null]
  student_id BIGINT [not null]
  enrollment_id BIGINT
  rating INT
  title VARCHAR(200)
  comment TEXT
  review_date TIMESTAMP
  is_verified_purchase BOOLEAN
  helpful_count INT
  active BOOLEAN

  indexes {
    (course_id, student_id) [unique]
  }
}

Table lms_announcement {
  id BIGSERIAL [pk]
  name VARCHAR(200)
  course_id BIGINT
  instructor_id BIGINT
  content TEXT
  publish_date TIMESTAMP
  is_published BOOLEAN
  notify_students BOOLEAN
  active BOOLEAN
}

Table lms_discussion {
  id BIGSERIAL [pk]
  name VARCHAR(200)
  course_id BIGINT
  lesson_id BIGINT
  author_id BIGINT
  content TEXT
  post_date TIMESTAMP
  is_pinned BOOLEAN
  reply_count INT
  view_count INT
  active BOOLEAN
}

/* ---------- SUPPORTING & ANALYTICS ---------- */

Table lms_course_tag {
  id BIGSERIAL [pk]
  name VARCHAR(100)
  color INT
}

Table lms_instructor_profile {
  id BIGSERIAL [pk]
  user_id BIGINT
  bio TEXT
  specialization VARCHAR(200)
  profile_image BYTEA
  total_courses INT
  total_students INT
  average_rating FLOAT
  linkedin_url VARCHAR(255)
  twitter_url VARCHAR(255)
  website_url VARCHAR(255)
}

Table lms_course_analytics {
  id BIGSERIAL [pk]
  course_id BIGINT
  period VARCHAR(20)
  date DATE
  enrollment_count INT
  completion_count INT
  revenue FLOAT
  average_rating FLOAT
  dropout_count INT
}

/* ---------- RELATIONSHIPS ---------- */

Ref: lms_course.category_id > lms_course_category.id
Ref: lms_course.certificate_template_id > lms_certificate_template.id
Ref: lms_chapter.course_id > lms_course.id
Ref: lms_lesson.chapter_id > lms_chapter.id
Ref: lms_lesson.course_id > lms_course.id
Ref: lms_lesson.quiz_id > lms_quiz.id
Ref: lms_enrollment.course_id > lms_course.id
Ref: lms_lesson_progress.enrollment_id > lms_enrollment.id
Ref: lms_lesson_progress.lesson_id > lms_lesson.id
Ref: lms_quiz_question.quiz_id > lms_quiz.id
Ref: lms_quiz_option.question_id > lms_quiz_question.id
Ref: lms_quiz_attempt.quiz_id > lms_quiz.id
Ref: lms_quiz_attempt.enrollment_id > lms_enrollment.id
Ref: lms_quiz_answer.attempt_id > lms_quiz_attempt.id
Ref: lms_certificate.enrollment_id > lms_enrollment.id
Ref: lms_review.course_id > lms_course.id
Ref: lms_announcement.course_id > lms_course.id
Ref: lms_discussion.course_id > lms_course.id
```
