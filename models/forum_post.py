# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import ValidationError
from datetime import timedelta


class ForumPost(models.Model):
    _name = 'lms.forum.post'
    _description = 'LMS Forum Post'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'is_pinned desc, create_date desc'
    _rec_name = 'title'

    # Basic Information
    title = fields.Char(
        string='Title',
        required=True,
        tracking=True
    )
    content = fields.Html(
        string='Content',
        required=True,
        sanitize=False
    )
    course_id = fields.Many2one(
        'lms.course',
        string='Course',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    lesson_id = fields.Many2one(
        'lms.lesson',
        string='Related Lesson',
        ondelete='set null',
        help='Optional: Link this discussion to a specific lesson'
    )
    
    # Author Information
    author_id = fields.Many2one(
        'res.users',
        string='Author',
        default=lambda self: self.env.user,
        required=True,
        ondelete='cascade'
    )
    author_name = fields.Char(
        related='author_id.name',
        string='Author Name',
        store=True
    )
    author_avatar = fields.Binary(
        related='author_id.image_128',
        string='Author Avatar'
    )
    
    # Post Properties
    post_type = fields.Selection([
        ('question', 'Question'),
        ('discussion', 'Discussion'),
        ('announcement', 'Announcement'),
    ], string='Type', default='discussion', required=True, tracking=True)
    
    is_pinned = fields.Boolean(
        string='Pinned',
        default=False,
        help='Pinned posts appear at the top'
    )
    is_locked = fields.Boolean(
        string='Locked',
        default=False,
        help='Locked posts cannot receive new replies'
    )
    is_resolved = fields.Boolean(
        string='Resolved',
        default=False,
        help='Mark question as resolved'
    )
    
    # Statistics
    reply_count = fields.Integer(
        string='Replies',
        compute='_compute_reply_count',
        store=True
    )
    view_count = fields.Integer(
        string='Views',
        default=0
    )
    like_count = fields.Integer(
        string='Likes',
        compute='_compute_like_count',
        store=True
    )
    
    # Relationships
    reply_ids = fields.One2many(
        'lms.forum.reply',
        'post_id',
        string='Replies'
    )
    like_ids = fields.Many2many(
        'res.users',
        'lms_forum_post_like_rel',
        'post_id',
        'user_id',
        string='Liked By'
    )
    tag_ids = fields.Many2many(
        'lms.forum.tag',
        string='Tags',
        help='Categorize discussions with tags'
    )
    
    # Computed Fields
    last_activity_date = fields.Datetime(
        string='Last Activity',
        compute='_compute_last_activity',
        store=True
    )
    is_author = fields.Boolean(
        string='Is Author',
        compute='_compute_is_author'
    )
    has_liked = fields.Boolean(
        string='Current User Liked',
        compute='_compute_has_liked'
    )
    course_name = fields.Char(
        related='course_id.name',
        string='Course Name',
        store=True
    )
    
    # State and Dates
    state = fields.Selection([
        ('draft', 'Draft'),
        ('published', 'Published'),
        ('archived', 'Archived'),
    ], string='Status', default='published', required=True, tracking=True)
    
    create_date = fields.Datetime(
        string='Created On',
        readonly=True
    )
    
    @api.depends('reply_ids')
    def _compute_reply_count(self):
        for post in self:
            post.reply_count = len(post.reply_ids)
    
    @api.depends('like_ids')
    def _compute_like_count(self):
        for post in self:
            post.like_count = len(post.like_ids)
    
    @api.depends('create_date', 'reply_ids.create_date')
    def _compute_last_activity(self):
        for post in self:
            if post.reply_ids:
                last_reply = max(post.reply_ids.mapped('create_date'))
                post.last_activity_date = max(post.create_date or fields.Datetime.now(), last_reply)
            else:
                post.last_activity_date = post.create_date or fields.Datetime.now()
    
    def _compute_is_author(self):
        current_user = self.env.user
        for post in self:
            post.is_author = post.author_id == current_user
    
    def _compute_has_liked(self):
        current_user = self.env.user
        for post in self:
            post.has_liked = current_user in post.like_ids
    
    @api.constrains('lesson_id', 'course_id')
    def _check_lesson_course(self):
        for post in self:
            if post.lesson_id and post.lesson_id.course_id != post.course_id:
                raise ValidationError(_('The lesson must belong to the selected course.'))
    
    def action_toggle_like(self):
        """Toggle like status for current user"""
        self.ensure_one()
        current_user = self.env.user
        if current_user in self.like_ids:
            self.like_ids = [(3, current_user.id)]
        else:
            self.like_ids = [(4, current_user.id)]
        return True
    
    def action_toggle_pin(self):
        """Toggle pinned status (instructors/managers only)"""
        self.ensure_one()
        self.is_pinned = not self.is_pinned
        return True
    
    def action_toggle_lock(self):
        """Toggle locked status (instructors/managers only)"""
        self.ensure_one()
        self.is_locked = not self.is_locked
        return True
    
    def action_mark_resolved(self):
        """Mark question as resolved"""
        self.ensure_one()
        self.is_resolved = True
        return True
    
    def action_mark_unresolved(self):
        """Mark question as unresolved"""
        self.ensure_one()
        self.is_resolved = False
        return True
    
    def action_increment_views(self):
        """Increment view count (called when post is opened)"""
        self.ensure_one()
        self.view_count += 1
        return True
    
    def action_archive(self):
        """Archive post"""
        self.state = 'archived'
        return True
    
    def action_unarchive(self):
        """Unarchive post"""
        self.state = 'published'
        return True

    # ========== CRON METHODS ==========
    @api.model
    def _cron_send_forum_digest(self):
        """Send weekly forum digest to course participants"""
        one_week_ago = fields.Datetime.now() - timedelta(days=7)
        
        # Get courses with forum activity in the last week
        recent_posts = self.search([
            ('create_date', '>=', one_week_ago),
            ('state', '=', 'published')
        ])
        
        courses = recent_posts.mapped('course_id')
        
        for course in courses:
            course_posts = recent_posts.filtered(lambda p: p.course_id == course)
            
            # Get enrolled students
            enrollments = course.enrollment_ids.filtered(lambda e: e.state in ['enrolled', 'in_progress'])
            
            for enrollment in enrollments:
                # Don't send digest to post authors
                user_posts = course_posts.filtered(lambda p: p.author_id == enrollment.student_id)
                if len(user_posts) == len(course_posts):
                    continue
                
                # Prepare and send digest email
                html = self._prepare_forum_digest_email(enrollment.student_id, course, course_posts)
                
                self.env['mail.mail'].sudo().create({
                    'subject': f'Forum Digest: {course.name}',
                    'body_html': html,
                    'email_to': enrollment.student_id.email,
                    'auto_delete': True,
                }).send()
        
        return True

    def _prepare_forum_digest_email(self, student, course, posts):
        """Prepare forum digest email HTML"""
        html = f'''
            <div style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
                <h2>Forum Activity This Week</h2>
                <p>Hi {student.name},</p>
                <p>Here's what's been happening in <strong>{course.name}</strong> forum:</p>
                
                <div style="background-color: #f8f9fa; padding: 20px; border-radius: 5px; margin: 20px 0;">
                    <h3>New Discussions ({len(posts)})</h3>
        '''
        
        for post in posts[:5]:  # Limit to 5 posts
            html += f'''
                <div style="border-bottom: 1px solid #dee2e6; padding: 15px 0;">
                    <h4 style="margin: 0 0 10px 0;">{post.title}</h4>
                    <p style="color: #6c757d; margin: 5px 0;">
                        by {post.author_id.name} | 
                        {post.reply_count} replies | 
                        {post.view_count} views
                    </p>
                    <a href="/my/forum/post/{post.id}" style="color: #007bff;">Read more →</a>
                </div>
            '''
        
        if len(posts) > 5:
            html += f'<p style="text-align: center; margin-top: 15px;"><em>...and {len(posts) - 5} more posts</em></p>'
        
        html += f'''
                </div>
                
                <div style="text-align: center; margin: 30px 0;">
                    <a href="/my/forum/{course.id}" 
                       style="background-color: #007bff; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block;">
                        Visit Forum
                    </a>
                </div>
                
                <p style="color: #6c757d; font-size: 12px; margin-top: 30px;">
                    You're receiving this because you're enrolled in {course.name}. 
                    <a href="/my/account">Manage email preferences</a>
                </p>
            </div>
        '''
        
        return html


class ForumReply(models.Model):
    _name = 'lms.forum.reply'
    _description = 'LMS Forum Reply'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'is_best_answer desc, create_date asc'
    
    # Basic Information
    content = fields.Html(
        string='Content',
        required=True,
        sanitize=False
    )
    post_id = fields.Many2one(
        'lms.forum.post',
        string='Post',
        required=True,
        ondelete='cascade'
    )
    
    # Author Information
    author_id = fields.Many2one(
        'res.users',
        string='Author',
        default=lambda self: self.env.user,
        required=True,
        ondelete='cascade'
    )
    author_name = fields.Char(
        related='author_id.name',
        string='Author Name',
        store=True
    )
    author_avatar = fields.Binary(
        related='author_id.image_128',
        string='Author Avatar'
    )
    
    # Reply Properties
    is_best_answer = fields.Boolean(
        string='Best Answer',
        default=False,
        help='Mark as the best answer (for questions)'
    )
    
    # Statistics
    like_count = fields.Integer(
        string='Likes',
        compute='_compute_like_count',
        store=True
    )
    like_ids = fields.Many2many(
        'res.users',
        'lms_forum_reply_like_rel',
        'reply_id',
        'user_id',
        string='Liked By'
    )
    
    # Computed Fields
    is_author = fields.Boolean(
        string='Is Author',
        compute='_compute_is_author'
    )
    has_liked = fields.Boolean(
        string='Current User Liked',
        compute='_compute_has_liked'
    )
    post_title = fields.Char(
        related='post_id.title',
        string='Post Title',
        store=True
    )
    
    create_date = fields.Datetime(
        string='Created On',
        readonly=True
    )
    
    @api.depends('like_ids')
    def _compute_like_count(self):
        for reply in self:
            reply.like_count = len(reply.like_ids)
    
    def _compute_is_author(self):
        current_user = self.env.user
        for reply in self:
            reply.is_author = reply.author_id == current_user
    
    def _compute_has_liked(self):
        current_user = self.env.user
        for reply in self:
            reply.has_liked = current_user in reply.like_ids
    
    @api.constrains('is_best_answer')
    def _check_best_answer(self):
        for reply in self:
            if reply.is_best_answer:
                # Only one best answer per post
                other_best = self.search([
                    ('post_id', '=', reply.post_id.id),
                    ('is_best_answer', '=', True),
                    ('id', '!=', reply.id)
                ])
                if other_best:
                    raise ValidationError(_('Only one reply can be marked as the best answer.'))
    
    def action_toggle_like(self):
        """Toggle like status for current user"""
        self.ensure_one()
        current_user = self.env.user
        if current_user in self.like_ids:
            self.like_ids = [(3, current_user.id)]
        else:
            self.like_ids = [(4, current_user.id)]
        return True
    
    def action_mark_best_answer(self):
        """Mark as best answer"""
        self.ensure_one()
        # Remove best answer from other replies
        other_best = self.search([
            ('post_id', '=', self.post_id.id),
            ('is_best_answer', '=', True),
            ('id', '!=', self.id)
        ])
        other_best.write({'is_best_answer': False})
        self.is_best_answer = True
        # Mark post as resolved
        self.post_id.is_resolved = True
        return True
    
    def action_unmark_best_answer(self):
        """Unmark as best answer"""
        self.ensure_one()
        self.is_best_answer = False
        return True


class ForumTag(models.Model):
    _name = 'lms.forum.tag'
    _description = 'LMS Forum Tag'
    _order = 'name'
    
    name = fields.Char(
        string='Tag Name',
        required=True,
        translate=True
    )
    color = fields.Integer(
        string='Color Index',
        default=0
    )
    post_count = fields.Integer(
        string='Posts',
        compute='_compute_post_count'
    )
    
    _sql_constraints = [
        ('name_unique', 'UNIQUE(name)', 'Tag name must be unique.')
    ]
    
    def _compute_post_count(self):
        for tag in self:
            tag.post_count = self.env['lms.forum.post'].search_count([('tag_ids', 'in', tag.id)])
