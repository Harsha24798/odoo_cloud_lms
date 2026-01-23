# Naming Conventions

## Models

### Technical Names

- Format: `module_name.model_name`
- Example: `lms.course`, `lms.course.category`
- Use dots to separate namespace
- All lowercase

### Python Class Names

- Format: `ModuleName + ModelName` in CamelCase
- Example: `LmsCourse`, `LmsCourseCategory`
- Remove dots and capitalize each word

## Fields

### Database Column Names

- snake_case
- Descriptive but concise
- Examples: `student_id`, `enrollment_date`, `is_published`

### Common Field Prefixes

- `is_` - Boolean fields: `is_active`, `is_published`
- `date_` - Date fields: `date_start`, `date_end`
- `total_` - Computed totals: `total_lessons`, `total_duration`
- `count_` - Computed counts: `count_students`

## Files

### Python Files

- snake_case.py
- Examples: `course.py`, `enrollment_wizard.py`

### XML Files

- snake_case_suffix.xml
- Examples: `course_view.xml`, `security.xml`, `menu.xml`

### Static Files

- CSS: kebab-case.css (`lms-styles.css`)
- JS: snake_case.js (`course_widget.js`)

## XML IDs

### Format

- `prefix_model_suffix`
- All lowercase with underscores

### Prefixes

- `view_` - Views: `view_lms_course_form`
- `action_` - Actions: `action_lms_course`
- `menu_` - Menus: `menu_lms_root`
- `group_` - Security groups: `group_lms_admin`
- `rule_` - Record rules: `rule_lms_course_instructor`
- `seq_` - Sequences: `seq_lms_course`
- `data_` - Data records: `data_lms_category_programming`

### Examples

```xml
<record id="view_lms_course_form" model="ir.ui.view">
<record id="action_lms_course" model="ir.actions.act_window">
<record id="menu_lms_courses" model="ir.ui.menu">
<record id="group_lms_admin" model="res.groups">
```

## Methods

### Python Methods

- snake_case
- Action methods: `action_confirm`, `action_cancel`
- Compute methods: `_compute_total`, `_compute_progress`
- Constraint methods: `_check_dates`, `_check_positive`
- Onchange methods: `_onchange_course_id`

## Variables

### Python Variables

- snake_case
- Local variables: `student_count`, `total_price`
- Constants: `UPPER_SNAKE_CASE` - `DEFAULT_DURATION = 60`

## Security

### Groups

- `group_module_role`
- Examples: `group_lms_student`, `group_lms_admin`

### Access Rights CSV

- `access_model_group`
- Example: `access_lms_course_student`

### Record Rules

- `model_group_rule`
- Example: `lms_course_student_rule`

---

**Consistency is key!** Follow these patterns throughout your module.
