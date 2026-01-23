# 04: Security

## 3-Layer Security Model

### Layer 1: Groups (Roles)

```xml
<record id="group_name" model="res.groups">
    <field name="name">Group Name</field>
    <field name="category_id" ref="module_category"/>
</record>
```

### Layer 2: Access Rights (Model-Level)

**File**: `security/ir.model.access.csv`

```csv
id,name,model_id:id,group_id:id,perm_read,perm_write,perm_create,perm_unlink
access_model_user,model.user,model_model,group_user,1,1,1,0
```

### Layer 3: Record Rules (Row-Level)

```xml
<record id="model_rule" model="ir.rule">
    <field name="name">Rule Name</field>
    <field name="model_id" ref="model_model"/>
    <field name="domain_force">[('user_id', '=', user.id)]</field>
    <field name="groups" eval="[(4, ref('group_user'))]"/>
    <field name="perm_read" eval="True"/>
    <field name="perm_write" eval="True"/>
</record>
```

## Common Domains

```python
# Current user's records
[('user_id', '=', user.id)]

# Published records OR user's records
['|', ('is_published', '=', True), ('user_id', '=', user.id)]

# All records (bypass rule for admin)
[(1, '=', 1)]
```

---

**See**: [phase-04-security.md](../phases/phase-04-security.md) for complete guide
