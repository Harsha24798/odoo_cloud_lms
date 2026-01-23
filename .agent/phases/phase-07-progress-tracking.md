# Phase 7: Progress Tracking

**Duration**: 4 days  
**Complexity**: ⭐⭐⭐⭐ Advanced

---

## 🎯 Objectives

- Track lesson completion
- Calculate course progress
- Monitor time spent
- Automate progress updates

---

## 🛠️ Implementation

### Lesson Progress Model

**File**: `cloud_lms/models/lesson_progress.py`

```python
from odoo import models, fields, api, _

class LmsLessonProgress(models.Model):
    _name = 'lms.lesson.progress'
    _description = 'Lesson Progress Tracking'
    _order = 'last_accessed desc'

    # Relations
    enrollment_id = fields.Many2one('lms.enrollment', required=True, ondelete='cascade')
    lesson_id = fields.Many2one('lms.lesson', required=True, ondelete='cascade')
    student_id = fields.Many2one(related='enrollment_id.student_id', store=True)
    course_id = fields.Many2one(related='lesson_id.course_id', store=True)

    # Progress
    is_completed = fields.Boolean(string='Completed', default=False)
    completion_date = fields.Datetime(string='Completion Date')
    time_spent = fields.Integer(string='Time Spent (minutes)', default=0)
    last_accessed = fields.Datetime(string='Last Accessed')

    # Quiz Score
    quiz_score = fields.Float(string='Quiz Score')
    quiz_passed = fields.Boolean(string='Quiz Passed')

    def action_mark_complete(self):
        """Mark lesson as completed."""
        self.write({
            'is_completed': True,
            'completion_date': fields.Datetime.now()
        })
        # Update enrollment progress
        self.enrollment_id._compute_progress()

    @api.model
    def track_access(self, lesson_id, enrollment_id):
        """Track when a student accesses a lesson."""
        progress = self.search([
            ('lesson_id', '=', lesson_id),
            ('enrollment_id', '=', enrollment_id)
        ], limit=1)

        if not progress:
            progress = self.create({
                'lesson_id': lesson_id,
                'enrollment_id': enrollment_id,
                'last_accessed': fields.Datetime.now()
            })
        else:
            progress.write({'last_accessed': fields.Datetime.now()})

        return progress
```

Update enrollment model to compute progress:

```python
    @api.depends('course_id', 'student_id')
    def _compute_progress(self):
        for enrollment in self:
            if enrollment.course_id and enrollment.student_id:
                total = enrollment.total_lessons
                if total > 0:
                    completed = self.env['lms.lesson.progress'].search_count([
                        ('enrollment_id', '=', enrollment.id),
                        ('is_completed', '=', True)
                    ])
                    enrollment.completed_lessons = completed
                    enrollment.progress_percentage = (completed / total) * 100
                else:
                    enrollment.progress_percentage = 0.0
                    enrollment.completed_lessons = 0
```

---

**Next**: Phase 8 - Quiz System
