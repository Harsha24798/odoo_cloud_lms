# Model Template - Copy & Customize

This template provides a standardized structure for creating Odoo models in the LMS project.

---

## Basic Model Template

```python
# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError, UserError


class ModelName(models.Model):
    """
    [Brief description of what this model represents]
    
    Example:
    This model represents individual lessons within a course chapter.
    Each lesson can contain video, document, text content, or a quiz.
    """
    
    # ========== MODEL CONFIGURATION ==========
    _name = 'lms.model_name'  # Technical name (table: lms_model_name)
    _description = 'LMS Model Description'  # Human-readable description
    _order = 'sequence, name'  # Default sorting
    _inherit = []  # Add 'mail.thread', 'mail.activity.mixin' if needed
    
    # Uncomment if you need hierarchy (parent-child)
    # _parent_name = 'parent_id'
    # _parent_store = True
    
    # ========== BASIC INFORMATION ==========
    name = fields.Char(
        string='Name',
        required=True,
        tracking=True,  # Track changes in chatter (requires mail.thread)
        translate=True,  # Multi-language support
        help='Display name for this record'
    )
    
    code = fields.Char(
        string='Code',
        required=False,
        copy=False,  # Don't copy when duplicating
        readonly=True,
        default='New',
        help='Unique identifier (auto-generated)'
    )
    
    description = fields.Text(
        string='Description',
        help='Detailed description'
    )
    
    # ========== RELATIONSHIPS ==========
    # Many2one: Link to single record
    parent_id = fields.Many2one(
        'lms.parent_model',
        string='Parent',
        required=True,
        ondelete='cascade',  # Delete this when parent deleted
        tracking=True,
        help='Parent record'
    )
    
    # One2many: Reverse of Many2one
    child_ids = fields.One2many(
        'lms.child_model',
        'parent_id',  # Field in child model
        string='Children',
        help='Related child records'
    )
    
    # Many2many: Link multiple records
    tag_ids = fields.Many2many(
        'lms.tag',
        'lms_model_tag_rel',  # Junction table name
        'model_id',  # Column for this model
        'tag_id',  # Column for other model
        string='Tags',
        help='Tags for filtering'
    )
    
    # ========== COMPUTED FIELDS ==========
    child_count = fields.Integer(
        string='Number of Children',
        compute='_compute_child_count',
        store=True,  # Save in database
        help='Total child records'
    )
    
    # ========== SELECTION FIELDS ==========
    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('archived', 'Archived')
    ], string='Status', default='draft', required=True, tracking=True)
    
    # ========== DATE FIELDS ==========
    date_field = fields.Date(
        string='Date',
        default=fields.Date.today,
        help='Date field'
    )
    
    datetime_field = fields.Datetime(
        string='DateTime',
        default=fields.Datetime.now,
        help='DateTime field'
    )
    
    # ========== NUMERIC FIELDS ==========
    price = fields.Monetary(
        string='Price',
        currency_field='currency_id',
        help='Price in selected currency'
    )
    
    currency_id = fields.Many2one(
        'res.currency',
        string='Currency',
        default=lambda self: self.env.company.currency_id
    )
    
    # ========== BOOLEAN FIELDS ==========
    is_active = fields.Boolean(
        string='Active',
        default=True,
        help='Active status'
    )
    
    # ========== BINARY FIELDS ==========
    image = fields.Binary(
        string='Image',
        attachment=True,
        help='Upload image'
    )
    
    image_filename = fields.Char(string='Image Filename')
    
    # ========== METADATA ==========
    sequence = fields.Integer(
        string='Sequence',
        default=10,
        help='Display order (lower = higher priority)'
    )
    
    active = fields.Boolean(
        string='Active',
        default=True,
        help='Uncheck to archive'
    )
    
    # ========== COMPUTED METHODS ==========
    
    @api.depends('child_ids')
    def _compute_child_count(self):
        """Calculate number of child records."""
        for record in self:
            record.child_count = len(record.child_ids)
    
    # ========== CONSTRAINTS ==========
    
    _sql_constraints = [
        ('code_unique', 'unique(code)', 'Code must be unique!'),
        ('name_unique', 'unique(name)', 'Name must be unique!'),
    ]
    
    @api.constrains('field_name')
    def _check_field_name(self):
        """Validate field values."""
        for record in self:
            if record.field_name < 0:
                raise ValidationError(_('Field cannot be negative!'))
    
    # ========== CRUD METHODS ==========
    
    @api.model
    def create(self, vals):
        """Override create to add custom logic."""
        # Generate code if not provided
        if vals.get('code', 'New') == 'New':
            vals['code'] = self.env['ir.sequence'].next_by_code('lms.model_name') or 'New'
        
        # Call parent create
        record = super(ModelName, self).create(vals)
        
        # Post-creation logic
        record.message_post(body=_('Record created!'))
        
        return record
    
    def write(self, vals):
        """Override write to add custom logic."""
        # Pre-update logic
        
        # Call parent write
        result = super(ModelName, self).write(vals)
        
        # Post-update logic
        
        return result
    
    def unlink(self):
        """Override unlink to add custom logic."""
        # Validation before delete
        for record in self:
            if record.state == 'active':
                raise UserError(_('Cannot delete active records!'))
        
        # Call parent unlink
        return super(ModelName, self).unlink()
    
    # ========== ACTION METHODS ==========
    
    def action_activate(self):
        """Activate the record."""
        for record in self:
            record.write({'state': 'active'})
            record.message_post(body=_('Record activated!'))
    
    def action_archive(self):
        """Archive the record."""
        for record in self:
            record.write({'state': 'archived', 'active': False})
            record.message_post(body=_('Record archived!'))
    
    # ========== BUSINESS LOGIC METHODS ==========
    
    def _custom_business_logic(self):
        """Custom business logic."""
        self.ensure_one()  # Ensure single record
        # Your logic here
        pass
    
    # ========== UTILITY METHODS ==========
    
    def name_get(self):
        """Customize display name."""
        result = []
        for record in self:
            name = f"[{record.code}] {record.name}"
            result.append((record.id, name))
        return result
```

---

## Template Usage Guide

### 1. Copy the Template
```bash
# Copy template to new file
cp implementation/model-template.py models/your_model.py
```

### 2. Replace Placeholders

**Find and Replace:**
- `ModelName` → `YourModelName` (PascalCase)
- `lms.model_name` → `lms.your_model` (snake_case with dots)
- `model_name` → `your_model` (snake_case)

**Example:**
```python
# For lms.lesson model:
class LmsLesson(models.Model):
    _name = 'lms.lesson'
    _description = 'LMS Lesson'
```

### 3. Remove Unused Sections

Only keep what you need:
- Remove `_parent_store` if not hierarchical
- Remove `mail.thread` if no chatter needed
- Remove unused field types
- Remove unused methods

### 4. Add Model-Specific Fields

Based on `schemas/models.md`, add specific fields for your model.

### 5. Update `models/__init__.py`

```python
from . import your_model
```

---

## Field Type Quick Reference

```python
# Text Fields
name = fields.Char(string='Name', size=100)
description = fields.Text(string='Description')
content = fields.Html(string='Content', sanitize=True)

# Numeric Fields
age = fields.Integer(string='Age')
price = fields.Float(string='Price', digits=(16, 2))
amount = fields.Monetary(string='Amount', currency_field='currency_id')

# Boolean
active = fields.Boolean(string='Active', default=True)

# Date/Time
date = fields.Date(string='Date', default=fields.Date.today)
datetime = fields.Datetime(string='DateTime', default=fields.Datetime.now)

# Selection
state = fields.Selection([('draft', 'Draft'), ('done', 'Done')], default='draft')

# Relations
parent_id = fields.Many2one('other.model', string='Parent')
child_ids = fields.One2many('other.model', 'parent_id', string='Children')
tag_ids = fields.Many2many('tag.model', string='Tags')

# Computed
total = fields.Float(compute='_compute_total', store=True)

# Related
parent_name = fields.Char(related='parent_id.name', store=True)

# Binary
file = fields.Binary(string='File', attachment=True)
filename = fields.Char(string='Filename')
```

---

## Common Patterns

### Pattern 1: Model with State Machine

```python
state = fields.Selection([
    ('draft', 'Draft'),
    ('confirmed', 'Confirmed'),
    ('done', 'Done'),
    ('canceled', 'Canceled')
], default='draft', tracking=True)

def action_confirm(self):
    self.write({'state': 'confirmed'})

def action_done(self):
    self.write({'state': 'done'})

def action_cancel(self):
    self.write({'state': 'canceled'})
```

### Pattern 2: Model with Auto-Generated Code

```python
code = fields.Char(default='New', copy=False, readonly=True)

@api.model
def create(self, vals):
    if vals.get('code', 'New') == 'New':
        vals['code'] = self.env['ir.sequence'].next_by_code('model.code')
    return super().create(vals)
```

### Pattern 3: Model with Progress Tracking

```python
progress = fields.Float(compute='_compute_progress', store=True)

@api.depends('completed_items', 'total_items')
def _compute_progress(self):
    for record in self:
        if record.total_items:
            record.progress = (record.completed_items / record.total_items) * 100
        else:
            record.progress = 0.0
```

### Pattern 4: Model with Validation

```python
@api.constrains('start_date', 'end_date')
def _check_dates(self):
    for record in self:
        if record.start_date and record.end_date:
            if record.start_date > record.end_date:
                raise ValidationError(_('End date must be after start date!'))
```

### Pattern 5: Model with mail.thread

```python
_inherit = ['mail.thread', 'mail.activity.mixin']

name = fields.Char(tracking=True)
state = fields.Selection(tracking=True)

def action_confirm(self):
    self.write({'state': 'confirmed'})
    self.message_post(body=_('Record confirmed!'))
```

---

## Checklist Before Committing

- [ ] Model name follows convention: `lms.model_name`
- [ ] Class name is PascalCase: `LmsModelName`
- [ ] File name is snake_case: `model_name.py`
- [ ] `_name` and `_description` set correctly
- [ ] All required fields marked with `required=True`
- [ ] Help text added to all fields
- [ ] Computed fields have `@api.depends()`
- [ ] Constraints implemented where needed
- [ ] SQL constraints have unique names
- [ ] Methods follow naming conventions
- [ ] Code is commented and documented
- [ ] Model imported in `models/__init__.py`
- [ ] Security access rights will be added later

---

## Next Steps

1. Create model file
2. Add to `models/__init__.py`
3. Update module (Apps → Upgrade)
4. Test in Python shell
5. Create views (next phase)
6. Add security (Phase 4)

---

**Reference**: See `schemas/models.md` for complete field definitions for each model.
