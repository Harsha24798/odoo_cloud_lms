# Phase 1: Foundation Setup

**Duration**: 2 days  
**Complexity**: ⭐ Beginner  
**Prerequisites**: None - Starting from scratch!

---

## 🎯 Learning Objectives

By the end of this phase, you will:

- ✅ Understand Odoo module structure
- ✅ Create a basic module skeleton
- ✅ Configure manifest file properly
- ✅ Install and verify the module in Odoo
- ✅ Understand Odoo's directory conventions

---

## 📚 Concepts to Learn

### 1. What is an Odoo Module?

An Odoo module is a **self-contained package** that adds features to Odoo. Think of it as a plugin or extension. Your `cloud_lms` will be a complete module.

### 2. Module Structure

Every Odoo module follows this structure:

```
module_name/
├── __init__.py          # Python package initializer
├── __manifest__.py      # Module metadata (like package.json)
├── models/              # Business logic (database models)
├── views/               # User interface (XML files)
├── security/            # Access control
├── data/                # Initial/demo data
├── static/              # Images, CSS, JS
└── controllers/         # Web routes (optional)
```

### 3. The Manifest File

The `__manifest__.py` is like your module's ID card. It tells Odoo:

- Module name and description
- Dependencies (which other modules it needs)
- What files to load
- Who created it

---

## 🛠️ Step-by-Step Implementation

### Step 1: Clean Up Existing Directory

Currently, `cloud_lms/` only has a `.git/` folder. Let's start fresh.

**Action**:

```python
# Nothing to do - we'll create new files
# The .git folder can stay for version control
```

### Step 2: Create `__init__.py` Files

Every Python package needs an `__init__.py` file. This tells Python "this directory is a package."

**File**: `cloud_lms/__init__.py`

```python
# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

from . import models
# from . import controllers  # Uncomment when we add controllers later
```

**Explanation**:

- `# -*- coding: utf-8 -*-` - Tells Python to use UTF-8 encoding (supports all characters)
- `from . import models` - Imports the models package (we'll create this next)
- The dot `.` means "current package"

**File**: `cloud_lms/models/__init__.py`

```python
# -*- coding: utf-8 -*-
# Part of EduFlow LMS. See LICENSE file for full copyright and licensing details.

# We'll import model files here as we create them
# from . import course
# from . import enrollment
# from . import lesson
```

**Explanation**:

- Right now it's empty (just comments)
- As we create model files, we'll uncomment the imports
- Each line imports a Python file from the models/ folder

### Step 3: Create the Manifest File

This is the **most important file** for module recognition.

**File**: `cloud_lms/__manifest__.py`

```python
# -*- coding: utf-8 -*-
{
    'name': 'EduFlow LMS',
    'version': '17.0.1.0.0',
    'category': 'Education',
    'summary': 'Complete Learning Management System for Online Courses',
    'description': """
        EduFlow LMS - Comprehensive Learning Management System
        ======================================================

        Features:
        ---------
        * Course Management (Categories, Chapters, Lessons)
        * Student Enrollment & Progress Tracking
        * Quiz & Assessment System
        * Certificate Generation
        * Instructor Portal
        * Student Portal
        * Video Streaming Support
        * Discussion Forums
        * Course Reviews & Ratings

        This module provides a complete solution for online education platforms,
        corporate training, and educational institutions.
    """,
    'author': 'Your Name',  # Change this to your name
    'website': 'https://github.com/yourusername/cloud_lms',  # Optional
    'license': 'LGPL-3',
    'depends': [
        'base',           # Core Odoo framework (always required)
        'mail',           # Messaging/chatter functionality
        'web',            # Web interface
        'portal',         # Student/instructor portal access
    ],
    'data': [
        # Security files will be loaded first
        # 'security/security.xml',
        # 'security/ir.model.access.csv',

        # Data files
        # 'data/sequence.xml',

        # Views
        # 'views/menu.xml',
        # 'views/course_view.xml',
    ],
    'demo': [
        # Demo data for testing
        # 'demo/demo_data.xml',
    ],
    'assets': {
        # Frontend assets (CSS, JS)
        # 'web.assets_backend': [
        #     'cloud_lms/static/src/css/lms.css',
        #     'cloud_lms/static/src/js/lms.js',
        # ],
    },
    'images': [
        'static/description/icon.png',
    ],
    'installable': True,
    'application': True,      # Shows in main app menu
    'auto_install': False,    # Don't auto-install
    'sequence': 1,
}
```

**Explanation of Key Fields**:

| Field         | Purpose                                         | Your Value                  |
| ------------- | ----------------------------------------------- | --------------------------- |
| `name`        | Display name in Odoo                            | "EduFlow LMS"               |
| `version`     | Module version (format: Odoo.major.minor.patch) | "17.0.1.0.0"                |
| `category`    | Where it appears in apps                        | "Education"                 |
| `depends`     | Required modules                                | base, mail, web, portal     |
| `data`        | XML files to load (order matters!)              | Currently empty (commented) |
| `application` | Show as main app                                | True                        |
| `installable` | Can be installed                                | True                        |

**Version Numbering**:

- `17` - Odoo version
- `.0` - Major version
- `.1` - Minor version
- `.0` - Patch version
- `.0` - Build number

### Step 4: Create Module Icon

Every Odoo module should have an icon (shown in Apps menu).

**File**: `cloud_lms/static/description/icon.png`

**Options**:

1. **Create a simple icon** (recommended for learning):
   - Create a 256x256 PNG image
   - Use any design tool or online generator
   - Name it `icon.png`

2. **Use a placeholder**:
   - Copy icon from another module: `om_hospital/static/description/icon.png`
3. **Skip for now**:
   - Odoo will use default icon
   - You can add later

**Action**:

- Create the folder structure: `cloud_lms/static/description/`
- Add any PNG file as `icon.png` (optional)

### Step 5: Create Empty Directories

To keep organized, create these directories now:

```
cloud_lms/
├── __init__.py                    ✅ Created
├── __manifest__.py                ✅ Created
├── models/
│   └── __init__.py                ✅ Created
├── views/                         📁 Create empty
├── security/                      📁 Create empty
├── data/                          📁 Create empty
├── controllers/                   📁 Create empty
├── static/
│   ├── description/
│   │   └── icon.png               🖼️ Optional
│   └── src/                       📁 Create empty
└── demo/                          📁 Create empty
```

**How to create** (do this manually in VSCode or via terminal):

```bash
# Windows (PowerShell from cloud_lms directory)
mkdir views, security, data, controllers, demo, static\src
```

---

## ✅ Validation Checklist

### File Structure Check

```
☐ cloud_lms/__init__.py exists
☐ cloud_lms/__manifest__.py exists with correct content
☐ cloud_lms/models/__init__.py exists
☐ All directories created (views, security, data, etc.)
☐ Icon file present (optional but recommended)
```

### Code Quality Check

```python
# Run these checks in cloud_lms/ directory

# 1. Check Python syntax
python -m py_compile __init__.py
python -m py_compile __manifest__.py

# 2. Check manifest is valid Python dictionary
python -c "import __manifest__; print(__manifest__.__dict__)"
```

### Module Installation Test

1. **Start Odoo server** (from `server/` directory):

```bash
# Windows PowerShell
.\odoo-bin -c odoo.conf --addons-path=../custom_addons,addons
```

2. **Access Odoo**:
   - Open browser: `http://localhost:8069`
   - Login (or create database if first time)

3. **Enable Developer Mode**:
   - Go to Settings
   - Scroll to bottom
   - Click "Activate the developer mode"

4. **Update Apps List**:
   - Go to Apps menu
   - Click "Update Apps List" (top menu)
   - Click "Update" in dialog

5. **Find Your Module**:
   - Remove "Apps" filter
   - Search "EduFlow LMS"
   - You should see your module!

6. **Install Module**:
   - Click "Install" button
   - If successful: ✅ Phase 1 Complete!
   - If error: See troubleshooting below

---

## 🐛 Common Issues & Solutions

### Issue 1: Module Not Appearing

**Symptom**: Can't find "EduFlow LMS" in Apps list

**Solutions**:

1. Check addons path in `odoo.conf`:

   ```ini
   addons_path = c:\Users\harsh\Desktop\Odoo\custom_addons,c:\Users\harsh\Desktop\Odoo\server\addons
   ```

2. Restart Odoo server after creating module

3. Update Apps List with developer mode enabled

4. Check file permissions (Windows: right-click folder → Properties → Security)

### Issue 2: Syntax Error in Manifest

**Symptom**: Error message when installing

**Solutions**:

1. Validate Python syntax:

   ```python
   python -m py_compile __manifest__.py
   ```

2. Common mistakes:
   - Missing comma after items
   - Mismatched quotes (' vs ")
   - Missing brackets

3. Copy the manifest code exactly from above

### Issue 3: Import Error

**Symptom**: `ImportError: No module named models`

**Solutions**:

1. Check `__init__.py` files exist
2. Check import statements match folder names
3. For now, models folder should only have `__init__.py` (other imports commented)

### Issue 4: Dependency Error

**Symptom**: "Depends on unavailable module"

**Solutions**:

1. Check all modules in `depends` list are installed:
   - `base` - Always available
   - `mail` - Install from Apps if missing
   - `web` - Always available
   - `portal` - Install from Apps if missing

2. Install missing dependencies first

---

## 📖 What You Learned

### Odoo Concepts Mastered

- ✅ Module structure and naming conventions
- ✅ Manifest file configuration
- ✅ Python package initialization
- ✅ Odoo's addon loading mechanism
- ✅ Module installation process

### Files Created

```
cloud_lms/
├── __init__.py          # Package initializer
├── __manifest__.py      # Module metadata
├── models/__init__.py   # Models package
└── static/description/icon.png  # Module icon
```

### Next Steps Preview

In **Phase 2**, you'll:

- Create your first Odoo model (`lms.course`)
- Learn about fields and ORM
- See data in the database
- Create basic views to display data

---

## 🎯 Success Criteria

You have successfully completed Phase 1 if:

1. ✅ Module appears in Apps list
2. ✅ Module installs without errors
3. ✅ No console errors in Odoo log
4. ✅ You understand manifest file structure
5. ✅ File structure matches the standard pattern

---

## 📝 Your Learning Notes

**What I found challenging:**

```
[Write here]
```

**Key insights:**

```
[Write here]
```

**Questions for later:**

```
[Write here]
```

---

**Time to move on?** → If all validation checks pass, proceed to `phase-02-basic-models.md`! 🚀

**Need help?** → Review `learning/01-odoo-basics.md` for fundamental concepts.
