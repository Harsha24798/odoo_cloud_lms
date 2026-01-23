# Design Patterns in Odoo

## 1. Inheritance Patterns

### Classical Inheritance (\_inherit same \_name)

```python
class ResPartner(models.Model):
    _inherit = 'res.partner'
    _name = 'res.partner'  # Optional, can be omitted

    student_id = fields.Char('Student ID')
```

**Use**: Extend existing model with new fields

### Prototype Inheritance (\_inherit without \_name)

```python
class MyModel(models.Model):
    _name = 'my.model'
    _inherit = 'mail.thread'
```

**Use**: Copy features from another model

### Delegation Inheritance (\_inherits)

```python
class Student(models.Model):
    _name = 'lms.student'
    _inherits = {'res.partner': 'partner_id'}

    partner_id = fields.Many2one('res.partner', required=True, ondelete='cascade')
```

**Use**: Automatic field delegation to parent

## 2. Mixin Patterns

### Mail Thread Mixin

```python
_inherit = ['mail.thread', 'mail.activity.mixin']
```

**Features**: Chatter, followers, activities, messages

### Portal Mixin

```python
_inherit = ['portal.mixin']
```

**Features**: Portal access URL, access token

### Website Mixin

```python
_inherit = ['website.seo.metadata', 'website.published.mixin']
```

**Features**: SEO fields, publish/unpublish

## 3. Workflow Pattern

```python
state = fields.Selection([
    ('draft', 'Draft'),
    ('confirmed', 'Confirmed'),
    ('done', 'Done'),
    ('cancelled', 'Cancelled')
], default='draft', tracking=True)

def action_confirm(self):
    if self.state != 'draft':
        raise ValidationError(_('Only draft records can be confirmed'))
    self.write({'state': 'confirmed'})
    # Additional logic...

def action_cancel(self):
    if self.state == 'done':
        raise ValidationError(_('Cannot cancel completed records'))
    self.write({'state': 'cancelled'})
```

## 4. Wizard Pattern (Transient Model)

```python
class EnrollmentWizard(models.TransientModel):
    _name = 'lms.enrollment.wizard'
    _description = 'Enrollment Wizard'

    course_id = fields.Many2one('lms.course', required=True)
    student_ids = fields.Many2many('res.partner')

    def action_enroll(self):
        for student in self.student_ids:
            self.env['lms.enrollment'].create({
                'course_id': self.course_id.id,
                'student_id': student.id
            })
        return {'type': 'ir.actions.act_window_close'}
```

## 5. Computed Fields Pattern

### Stored Computed Field

```python
total = fields.Float(compute='_compute_total', store=True)

@api.depends('line_ids.price')
def _compute_total(self):
    for record in self:
        record.total = sum(record.line_ids.mapped('price'))
```

### On-the-fly Computed Field

```python
display_name = fields.Char(compute='_compute_display_name')

def _compute_display_name(self):
    for record in self:
        record.display_name = f"{record.code} - {record.name}"
```

## 6. Related Fields Pattern

```python
# Instead of computing, use related
course_instructor_id = fields.Many2one(
    related='course_id.instructor_id',
    string='Course Instructor',
    store=True  # Optional: store for performance
)
```

## 7. Sequence Pattern

```python
@api.model
def create(self, vals):
    if vals.get('name', 'New') == 'New':
        vals['name'] = self.env['ir.sequence'].next_by_code('lms.course') or 'New'
    return super(LmsCourse, self).create(vals)
```

## 8. Record Rules Pattern

```python
# Soft delete pattern
active = fields.Boolean(default=True)

# Archive instead of delete
def action_archive(self):
    self.write({'active': False})
```

## 9. Many2many Through Pattern

```python
class CourseStudent(models.Model):
    _name = 'lms.course.student'

    course_id = fields.Many2one('lms.course', required=True)
    student_id = fields.Many2one('res.partner', required=True)
    enrollment_date = fields.Date(default=fields.Date.today)
    grade = fields.Float()

class Course(models.Model):
    _name = 'lms.course'

    student_ids = fields.Many2many(
        'res.partner',
        'lms_course_student',  # relation table
        'course_id',           # column1
        'student_id',          # column2
        string='Students'
    )
```

## 10. Singleton Pattern

```python
class LmsSettings(models.Model):
    _name = 'lms.settings'

    @api.model
    def get_settings(self):
        settings = self.search([], limit=1)
        if not settings:
            settings = self.create({})
        return settings
```

---

**Recommendation**: Study existing Odoo modules to see these patterns in action
