# Performance Optimization

## Database Optimization

### 1. Indexing Strategy

```python
class LmsCourse(models.Model):
    _name = 'lms.course'

    # Add index for frequently searched/filtered fields
    code = fields.Char(index=True)
    instructor_id = fields.Many2one('res.users', index=True)
    category_id = fields.Many2one('lms.course.category', index=True)
```

**When to Index:**

- Foreign keys (Many2one fields)
- Fields used in search domains
- Fields used for sorting
- Fields with high cardinality

**When NOT to Index:**

- Boolean fields (low cardinality)
- Rarely queried fields
- Very large text fields

### 2. Computed Field Storage

```python
# ✅ GOOD: Store computed field used in searches/reports
total_lessons = fields.Integer(compute='_compute_lesson_count', store=True)

# ❌ BAD: Store rarely used computed field
display_name = fields.Char(compute='_compute_display_name', store=True)
```

### 3. Efficient Queries

```python
# ❌ BAD: N+1 query problem
for course in courses:
    print(course.instructor_id.name)  # Queries for each course!

# ✅ GOOD: Prefetch with read()
course_data = courses.read(['name', 'instructor_id'])

# ✅ BETTER: ORM prefetches automatically in most cases
courses = self.env['lms.course'].search([])
instructor_names = courses.mapped('instructor_id.name')  # Single query!
```

### 4. Limit Search Results

```python
# ❌ BAD: Load all records
all_courses = self.env['lms.course'].search([])

# ✅ GOOD: Paginate
courses = self.env['lms.course'].search([], limit=50, offset=0)

# ✅ GOOD: Use search_count for counts
count = self.env['lms.course'].search_count([('state', '=', 'published')])
```

## ORM Performance Tips

### 1. Batch Operations

```python
# ❌ BAD: Multiple write calls
for student in students:
    student.write({'state': 'enrolled'})

# ✅ GOOD: Single batch update
students.write({'state': 'enrolled'})
```

### 2. Use mapped() Instead of Loops

```python
# ❌ BAD: Loop with append
instructor_ids = []
for course in courses:
    instructor_ids.append(course.instructor_id.id)

# ✅ GOOD: Use mapped()
instructor_ids = courses.mapped('instructor_id.id')
```

### 3. Filtered() for In-Memory Filtering

```python
# If records already loaded, filter in memory
published = courses.filtered(lambda c: c.is_published)

# Otherwise, use domain in search
published = self.env['lms.course'].search([('is_published', '=', True)])
```

### 4. Reduce Database Round-Trips

```python
# ❌ BAD: Multiple queries
course = self.env['lms.course'].browse(course_id)
instructor = course.instructor_id
chapters = course.chapter_ids

# ✅ GOOD: Single query with prefetch
course = self.env['lms.course'].browse(course_id)
data = course.read(['name', 'instructor_id', 'chapter_ids'])[0]
```

## Computed Fields Optimization

### 1. Minimize Dependencies

```python
# ❌ BAD: Recomputes on any field change
@api.depends()  # No dependencies = always recompute
def _compute_name(self):
    ...

# ✅ GOOD: Specific dependencies
@api.depends('first_name', 'last_name')
def _compute_full_name(self):
    ...
```

### 2. Avoid Expensive Computations

```python
# ❌ BAD: Heavy computation in compute method
@api.depends('enrollment_ids')
def _compute_stats(self):
    for course in self:
        # Complex analytics...
        course.complex_stat = expensive_calculation()

# ✅ GOOD: Use scheduled action for heavy computations
def _cron_update_statistics(self):
    courses = self.search([])
    for course in courses:
        course.complex_stat = expensive_calculation()
```

## View Performance

### 1. Lazy Loading in Kanban

```xml
<!-- Load only required fields -->
<kanban>
    <field name="id"/>
    <field name="name"/>
    <field name="cover_image"/>
    <!-- Don't load all fields -->
</kanban>
```

### 2. Limit Tree View Results

```xml
<tree limit="80" default_order="create_date desc">
    ...
</tree>
```

### 3. Use Groups Wisely

```xml
<!-- ❌ BAD: Fetches all records for grouping -->
<tree default_group_by="instructor_id">

<!-- ✅ GOOD: Use when necessary, with limit -->
<tree default_group_by="state" limit="50">
```

## Caching Strategies

### 1. Python Level Cache

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_settings():
    return self.env['lms.settings'].search([], limit=1)
```

### 2. Odoo Cache

```python
# Use @api.depends for automatic caching
@api.depends('price', 'discount')
def _compute_final_price(self):
    for record in self:
        record.final_price = record.price * (1 - record.discount / 100)
```

## File Upload Optimization

### 1. Attachments

```python
# ✅ Store files as attachments (stored in filestore)
cover_image = fields.Binary(attachment=True)

# Use image resize
cover_image_medium = fields.Binary(
    "Medium-sized image",
    compute='_compute_images', store=True, attachment=True
)
```

### 2. Lazy Loading

```python
# Don't load binary fields by default
video_file = fields.Binary(attachment=True)

# Load when needed
course = self.env['lms.course'].browse(id)
video = course.with_context(bin_size=False).video_file
```

## Server Configuration

### odoo.conf

```ini
[options]
# Workers (CPU cores * 2 + 1)
workers = 5

# Memory limits
limit_memory_hard = 2684354560  # 2.5GB
limit_memory_soft = 2147483648  # 2GB

# Time limits
limit_time_cpu = 600   # 10 minutes
limit_time_real = 1200 # 20 minutes

# Database
db_maxconn = 64

# Logging
log_level = warn
log_handler = :INFO
```

## Performance Monitoring

### 1. Enable Profiling

```python
import cProfile
import pstats

def profile_method(self):
    profiler = cProfile.Profile()
    profiler.enable()

    # Your code here
    result = self.expensive_operation()

    profiler.disable()
    stats = pstats.Stats(profiler)
    stats.sort_stats('cumtime')
    stats.print_stats(10)

    return result
```

### 2. SQL Query Logging

```python
# Enable SQL logging
import logging
_logger = logging.getLogger(__name__)

# Log queries
self.env.cr.execute("EXPLAIN ANALYZE SELECT ...")
_logger.info(self.env.cr.fetchall())
```

### 3. Performance Testing

```python
import time

start = time.time()
result = self.my_method()
duration = time.time() - start

_logger.info(f"Method took {duration:.2f} seconds")
```

## Checklist

- [ ] Indexes on foreign keys and search fields
- [ ] Store only necessary computed fields
- [ ] Use batch operations instead of loops
- [ ] Limit search results with pagination
- [ ] Optimize computed field dependencies
- [ ] Lazy load binary fields
- [ ] Configure workers in production
- [ ] Enable query logging for optimization
- [ ] Regular database vacuum
- [ ] Monitor slow queries
- [ ] Use CDN for static assets
- [ ] Enable gzip compression
- [ ] Implement caching where appropriate

---

**Rule of Thumb**: Measure first, optimize second!
