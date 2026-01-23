# 02: Models & ORM Deep Dive

## Odoo ORM Basics

### Creating Models

```python
from odoo import models, fields, api

class MyModel(models.Model):
    _name = 'my.model'
    _description = 'My Model Description'

    name = fields.Char(string='Name', required=True)
```

### Field Types Reference

**Basic Fields:**

- `Char` - Short text
- `Text` - Long text
- `Html` - Rich text editor
- `Integer` - Whole numbers
- `Float` - Decimal numbers
- `Boolean` - True/False
- `Date` / `Datetime` - Dates

**Relational Fields:**

- `Many2one` - Foreign key (belongs to one)
- `One2many` - Reverse relation (has many)
- `Many2many` - Junction table (many to many)

**Special Fields:**

- `Binary` - File uploads
- `Selection` - Dropdown list
- `Monetary` - Currency amounts
- `Reference` - Dynamic relation

### CRUD Operations

```python
# CREATE
record = self.env['model.name'].create({'field': 'value'})

# READ
records = self.env['model.name'].search([('field', '=', 'value')])
record = self.env['model.name'].browse(id)

# UPDATE
record.write({'field': 'new_value'})
record.field = 'new_value'  # Shorthand

# DELETE
record.unlink()
```

### Search Domains

```python
# Equals
[('field', '=', value)]

# Not equals
[('field', '!=', value)]

# Greater/Less than
[('field', '>', value)]
[('field', '<', value)]

# In list
[('field', 'in', [val1, val2])]

# Contains (for text)
[('field', 'ilike', '%search%')]

# AND (default)
[('field1', '=', val1), ('field2', '=', val2)]

# OR
['|', ('field1', '=', val1), ('field2', '=', val2)]

# Complex
['|', ('field1', '=', val1), '&', ('field2', '>', val2), ('field3', '<', val3)]
```

### Computed Fields

```python
@api.depends('field1', 'field2')
def _compute_total(self):
    for record in self:
        record.total = record.field1 + record.field2
```

### Constraints

```python
@api.constrains('field1')
def _check_field1(self):
    for record in self:
        if record.field1 < 0:
            raise ValidationError(_('Field1 must be positive'))
```

### Inheritance

```python
# Extend existing model
class ResPartner(models.Model):
    _inherit = 'res.partner'

    new_field = fields.Char()

# Mixin inheritance
class MyModel(models.Model):
    _name = 'my.model'
    _inherit = ['mail.thread', 'mail.activity.mixin']
```

---

**See**: [schemas/field-reference.md](../schemas/field-reference.md) for complete field guide
