# Security Architecture

## Defense in Depth Strategy

Odoo implements multiple security layers to ensure comprehensive protection:

```
┌─────────────────────────────────────┐
│  Layer 1: Authentication            │
│  - Login credentials                │
│  - Session management               │
└─────────────────────────────────────┘
           ↓
┌─────────────────────────────────────┐
│  Layer 2: Groups (Role-Based)       │
│  - User roles assignment            │
│  - Group hierarchy                  │
└─────────────────────────────────────┘
           ↓
┌─────────────────────────────────────┐
│  Layer 3: Access Rights (Model)     │
│  - CRUD permissions per model       │
│  - Per group configuration          │
└─────────────────────────────────────┘
           ↓
┌─────────────────────────────────────┐
│  Layer 4: Record Rules (Row-Level)  │
│  - Domain-based filtering           │
│  - User/group specific rules        │
└─────────────────────────────────────┘
           ↓
┌─────────────────────────────────────┐
│  Layer 5: Field-Level Security      │
│  - groups attribute in fields       │
│  - Conditional visibility           │
└─────────────────────────────────────┘
```

## Security Group Hierarchy

```python
# Example hierarchy for LMS

group_lms_admin           # Full access
    ↓ (implied_ids)
group_lms_manager         # Manage all courses
    ↓ (implied_ids)
group_lms_instructor      # Manage own courses
    ↓ (implied_ids)
group_lms_student         # Access enrolled courses
```

## Access Control Matrix

| Model           | Student          | Instructor             | Manager    | Admin      |
| --------------- | ---------------- | ---------------------- | ---------- | ---------- |
| lms.course      | Read (published) | CRUD (own)             | CRUD (all) | CRUD (all) |
| lms.chapter     | Read             | CRUD (own courses)     | CRUD       | CRUD       |
| lms.lesson      | Read             | CRUD (own courses)     | CRUD       | CRUD       |
| lms.enrollment  | Read (own)       | Read (course students) | CRUD       | CRUD       |
| lms.quiz        | Read             | CRUD (own)             | CRUD       | CRUD       |
| lms.certificate | Read (own)       | Read (students)        | CRUD       | CRUD       |

## Record Rule Examples

### 1. Own Records Only

```python
domain = [('create_uid', '=', user.id)]
```

### 2. Department/Team Records

```python
domain = [('department_id', '=', user.department_id.id)]
```

### 3. Public + Own Records

```python
domain = ['|', ('is_public', '=', True), ('user_id', '=', user.id)]
```

### 4. Hierarchical Access

```python
# Manager sees own + subordinates' records
domain = ['|',
    ('user_id', '=', user.id),
    ('user_id.parent_id', '=', user.id)
]
```

### 5. Complex Conditions

```python
domain = [
    '|',
        ('is_published', '=', True),
        '&',
            ('instructor_id', '=', user.id),
            ('state', '!=', 'archived')
]
```

## Field-Level Security

### Hide Fields from Groups

```xml
<field name="cost_price" groups="base.group_system"/>
<field name="internal_notes" groups="cloud_lms.group_lms_manager"/>
```

### Readonly for Specific Groups

```xml
<field name="state" readonly="1"
       groups="cloud_lms.group_lms_student"/>
```

### Dynamic Security

```python
# In model
cost_price = fields.Float(
    string='Cost Price',
    groups='base.group_system'
)
```

## Security Best Practices

### 1. Principle of Least Privilege

- Grant minimum necessary permissions
- Start restrictive, expand as needed
- Regular audit of permissions

### 2. Defense in Depth

- Don't rely on single security layer
- Combine groups + access rights + record rules
- Validate in Python code too

### 3. Secure by Default

```python
@api.model
def create(self, vals):
    # Ensure user can only assign themselves
    if not self.env.user.has_group('group_manager'):
        vals['user_id'] = self.env.user.id
    return super().create(vals)
```

### 4. Audit Trail

```python
# Enable tracking
_inherit = ['mail.thread']

# Track important fields
field_name = fields.Char(tracking=True)
state = fields.Selection(tracking=True)
```

### 5. SQL Injection Prevention

```python
# NEVER do this:
self.env.cr.execute(f"SELECT * FROM table WHERE id = {user_input}")

# Always use parameterized queries:
self.env.cr.execute("SELECT * FROM table WHERE id = %s", (user_input,))
```

### 6. XSS Prevention

```xml
<!-- Escape user input -->
<t t-esc="user_input"/>

<!-- Only for trusted HTML -->
<t t-raw="trusted_html"/>
```

## Common Security Pitfalls

### ❌ Bypassing ORM

```python
# BAD: Bypasses record rules
self.env.cr.execute("UPDATE lms_course SET state='published'")

# GOOD: Uses ORM with security
self.env['lms.course'].browse(ids).write({'state': 'published'})
```

### ❌ Using sudo() Carelessly

```python
# BAD: Gives unrestricted access
courses = self.env['lms.course'].sudo().search([])

# GOOD: Limited scope
course = self.env['lms.course'].sudo().browse(id).name  # Read name only
```

### ❌ Exposing Sensitive Data

```python
# BAD: Returns all fields including password
return user.read()[0]

# GOOD: Return only safe fields
return {
    'name': user.name,
    'email': user.email
}
```

## Security Checklist

- [ ] Security groups defined with proper hierarchy
- [ ] Access rights CSV includes all models
- [ ] Record rules implemented for sensitive data
- [ ] Field-level security for sensitive fields
- [ ] Input validation in Python constraints
- [ ] SQL injection prevention (use ORM)
- [ ] XSS prevention (escape user input)
- [ ] Proper use of sudo()
- [ ] Audit logging enabled (mail.thread)
- [ ] Regular security reviews
- [ ] Password policy configured
- [ ] Session timeout configured
- [ ] HTTPS enforced in production
- [ ] Database backups encrypted

---

**Remember**: Security is not a feature, it's a requirement!
