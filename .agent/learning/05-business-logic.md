# 05: Business Logic

## Methods & Actions

### Button Actions

```python
def action_confirm(self):
    """Confirm the record."""
    for record in self:
        record.state = 'confirmed'
    return True
```

### Wizard Actions

```python
def action_open_wizard(self):
    """Open wizard."""
    return {
        'name': 'Wizard',
        'type': 'ir.actions.act_window',
        'res_model': 'wizard.model',
        'view_mode': 'form',
        'target': 'new',
        'context': {'default_field': self.id}
    }
```

### CRUD Overrides

```python
@api.model
def create(self, vals):
    # Custom logic before create
    return super(MyModel, self).create(vals)

def write(self, vals):
    # Custom logic before update
    return super(MyModel, self).write(vals)

def unlink(self):
    # Custom logic before delete
    return super(MyModel, self).unlink()
```

## Decorators

```python
@api.depends('field1', 'field2')
def _compute_field(self):
    """Computed field."""

@api.constrains('field')
def _check_field(self):
    """Validation constraint."""

@api.onchange('field')
def _onchange_field(self):
    """On change handler."""

@api.model
def my_method(self, params):
    """Model-level method."""
```

## Workflow States

```python
state = fields.Selection([
    ('draft', 'Draft'),
    ('confirmed', 'Confirmed'),
    ('done', 'Done'),
    ('cancelled', 'Cancelled')
], default='draft', tracking=True)

def action_confirm(self):
    self.write({'state': 'confirmed'})
```

---

**See**: Existing modules for real examples
