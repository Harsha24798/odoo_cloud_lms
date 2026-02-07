# Cloud LMS - AI Development Guidelines

## Code Style Conventions

### Python Models ([course.py](models/course.py), [chapter.py](models/chapter.py), [lesson.py](models/lesson.py))

- **File Header**: Always include `# -*- coding: utf-8 -*-` and license comment
- **Imports**: Standard order: `odoo imports` → `odoo.exceptions` → `datetime`
- **Field Sections**: Use `# ========== SECTION_NAME ==========` separators (e.g., BASIC INFORMATION, RELATIONSHIPS, COMPUTED FIELDS)
- **Docstrings**: Required for classes and complex methods. Format: Triple-quoted, one-line summary
- **Field Parameters**: Always specify `string`, `help`, and `tracking=True` for important fields
- **Field Options**: Use `ondelete='cascade'` for parent relationships, `ondelete='restrict'` for references
- **Computed Fields**: Include `store=True` when values are used in searches/filters
- **Related Fields**: Always set `store=True, readonly=True` for performance

### XML Views ([course_view.xml](views/course_view.xml), [chapter_view.xml](views/chapter_view.xml))

- **Record IDs**: Format `{model}_view_{type}` (e.g., `lms_course_view_form`)
- **Field Names**: Use `name` attribute for view identification: `{model}.view.{type}`
- **Widget Usage**: `statusbar`, `handle` (sequence), `many2many_tags`, `image`, `float_time`, `monetary`
- **Buttons**: Use `class="oe_highlight"` for primary actions, `icon="fa-{name}"` for stat buttons
- **Notebook Pages**: Group related fields logically (Description, Content, Settings, etc.)

## Architecture Patterns

### Model Inheritance

- **Standard**: `_inherit = ['mail.thread', 'mail.activity.mixin']` for main models (course, enrollment, lesson)
- **Simple**: `_inherit = ['mail.thread']` for secondary models (chapter)
- **Ordering**: Always define `_order` (e.g., `'sequence, name'` or `'enroll_date desc, id desc'`)

### Hierarchical Structure

```
Course (lms.course)
  └─ Chapters (lms.chapter) - One2many with cascade delete
      └─ Lessons (lms.lesson) - One2many with cascade delete
          └─ Quiz (lms.quiz) - Many2one
```

### Security Architecture ([security/](security/))

1. **Groups** (4 levels): Student → Instructor → Manager → Admin (each implies previous)
2. **Access Rights** (ir.model.access.csv): Separate lines per model+group (read,write,create,unlink)
3. **Record Rules** (security.xml): Domain-based access (students see published, instructors see own)

### Computed Field Pattern

```python
@api.depends('chapter_ids')
def _compute_chapter_count(self):
    for record in self:
        record.chapter_count = len(record.chapter_ids)
```

### Constraints

- **SQL**: Format `('field_rule', 'check(condition)', 'Error message!')`
- **Python**: Use `@api.constrains('field1', 'field2')` with `raise ValidationError(_(message))`

## Build and Installation

### Module Installation

```bash
# From workspace root
python server/odoo-bin -c server/odoo.conf -u cloud_lms -d your_database
```

### Configuration ([odoo.conf](../server/odoo.conf))

- `addons_path`: Must include both `server/odoo/addons` and `custom_addons`
- `db_user/db_password`: PostgreSQL credentials (default: odoo/odoo)
- `http_port`: Default 8069

### Data Loading Order (**manifest**.py)

1. Security files FIRST: `security/security.xml`, `security/ir.model.access.csv`
2. Data files: `data/sequence.xml` (for auto-numbering)
3. Views last: `views/*.xml`

## Project Conventions

### Field Organization

1. Basic info (name, code, description)
2. Relationships (Many2one, One2many, Many2many)
3. Computed fields
4. Settings/metadata (sequence, active, state)

### Naming Standards

- **Models**: `lms.{noun}` (lms.course, lms.enrollment)
- **Variables**: snake_case for fields, CamelCase for classes
- **Sequences**: `{MODEL_PREFIX}{5digits}` (COURSE00001)

### State Management

- **States**: `draft → published → archived` or `draft → enrolled → in_progress → completed`
- **Methods**: `action_{verb}` (action_publish, action_enroll)
- **Tracking**: Always use `tracking=True` on state fields

### Smart Buttons Pattern

```python
def action_view_related(self):
    return {
        'name': _('Title'),
        'type': 'ir.actions.act_window',
        'res_model': 'target.model',
        'view_mode': 'tree,form',
        'domain': [('field', '=', self.id)],
        'context': {'default_field': self.id},
    }
```

## Integration Points

### Dependencies ([**manifest**.py](../cloud_lms/__manifest__.py))

- `base`: Core Odoo (required)
- `mail`: Chatter/messaging (mail.thread, mail.activity.mixin)
- `web`: Web interface
- `portal`: External user access (future: student/instructor portals)

### External Systems (Planned)

- Video platforms: YouTube, Vimeo (via video_url field)
- Payment gateways: Integrated via Odoo's sale/payment modules
- SCORM: lesson_type field prepared for e-learning standards

## Development Workflow

### Phase-based Development

- Each phase documented in [PROJECT_STATUS.md](PROJECT_STATUS.md)
- Models → Security → Views → Actions → Tests
- Always update module version in **manifest**.py

### Testing Approach

- Use demo data in `demo/` folder for manual testing
- Test security with different user groups
- Verify constraints and computed fields

---

**Module**: EduFlow LMS 17.0.1.0.0 | **Author**: Harsha Madushan | **License**: LGPL-3
