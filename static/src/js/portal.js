/* EduFlow LMS Portal JavaScript */

odoo.define('cloud_lms.portal', function (require) {
    'use strict';

    var publicWidget = require('web.public.widget');
    var ajax = require('web.ajax');

    // Video Player Widget
    publicWidget.registry.LMSVideoPlayer = publicWidget.Widget.extend({
        selector: '.lms-video-player',
        
        start: function () {
            this._super.apply(this, arguments);
            this._initializePlayer();
            this._setupProgressTracking();
        },

        _initializePlayer: function () {
            var self = this;
            var $video = this.$('video, iframe');
            
            if ($video.length === 0) return;

            // HTML5 Video
            if ($video.is('video')) {
                var video = $video[0];
                
                // Resume from last position
                var savedPosition = localStorage.getItem('lesson_' + this.$el.data('lesson-id') + '_position');
                if (savedPosition) {
                    video.currentTime = parseFloat(savedPosition);
                }

                // Track progress
                video.addEventListener('timeupdate', function () {
                    self._trackProgress(video.currentTime, video.duration);
                    
                    // Auto-complete at 90%
                    if (video.currentTime / video.duration >= 0.9) {
                        self._markComplete();
                    }
                });

                // Save position on pause
                video.addEventListener('pause', function () {
                    localStorage.setItem('lesson_' + self.$el.data('lesson-id') + '_position', video.currentTime);
                });
            }

            // YouTube Player (requires YouTube IFrame API)
            if ($video.is('iframe') && $video.attr('src').indexOf('youtube.com') !== -1) {
                this._initYouTubePlayer($video);
            }
        },

        _initYouTubePlayer: function ($iframe) {
            var self = this;
            var player;
            
            // Load YouTube API
            if (typeof YT === 'undefined') {
                var tag = document.createElement('script');
                tag.src = 'https://www.youtube.com/iframe_api';
                var firstScriptTag = document.getElementsByTagName('script')[0];
                firstScriptTag.parentNode.insertBefore(tag, firstScriptTag);
            }

            window.onYouTubeIframeAPIReady = function () {
                player = new YT.Player($iframe.attr('id'), {
                    events: {
                        'onStateChange': function (event) {
                            if (event.data === YT.PlayerState.ENDED) {
                                self._markComplete();
                            } else if (event.data === YT.PlayerState.PLAYING) {
                                self._startProgressTracking(player);
                            }
                        }
                    }
                });
            };
        },

        _setupProgressTracking: function () {
            var self = this;
            this.progressInterval = setInterval(function () {
                self._saveProgress();
            }, 30000); // Save every 30 seconds
        },

        _trackProgress: function (currentTime, duration) {
            var percent = (currentTime / duration) * 100;
            this.$('.progress-bar').css('width', percent + '%');
        },

        _saveProgress: function () {
            var lessonId = this.$el.data('lesson-id');
            if (!lessonId) return;

            ajax.jsonRpc('/my/lesson/' + lessonId + '/save_progress', 'call', {
                progress_data: {
                    time_spent: 30 // 30 seconds increment
                }
            });
        },

        _markComplete: function () {
            var lessonId = this.$el.data('lesson-id');
            if (!lessonId) return;

            ajax.jsonRpc('/my/lesson/' + lessonId + '/mark_complete', 'call', {})
                .then(function (result) {
                    if (result.success) {
                        self._showCompletionMessage();
                    }
                });
        },

        _showCompletionMessage: function () {
            var $message = $('<div class="alert alert-success alert-dismissible fade show">')
                .html('<i class="fa fa-check-circle"></i> Lesson completed! ' +
                      '<button type="button" class="close" data-dismiss="alert">&times;</button>');
            this.$el.prepend($message);
        },
        
        destroy: function () {
            clearInterval(this.progressInterval);
            this._super.apply(this, arguments);
        }
    });

    // Course Filter Widget
    publicWidget.registry.LMSCourseFilter = publicWidget.Widget.extend({
        selector: '.lms-course-catalog',
        events: {
            'change .filter-category': '_onCategoryChange',
            'change .filter-level': '_onLevelChange',
            'click .filter-tag': '_onTagClick',
            'submit .search-form': '_onSearch',
        },

        _onCategoryChange: function (ev) {
            this._applyFilters();
        },

        _onLevelChange: function (ev) {
            this._applyFilters();
        },

        _onTagClick: function (ev) {
            ev.preventDefault();
            $(ev.currentTarget).toggleClass('active');
            this._applyFilters();
        },

        _onSearch: function (ev) {
            ev.preventDefault();
            this._applyFilters();
        },

        _applyFilters: function () {
            var searchQuery = this.$('.search-input').val();
            var category = this.$('.filter-category').val();
            var level = this.$('.filter-level').val();
            var tags = [];
            
            this.$('.filter-tag.active').each(function () {
                tags.push($(this).data('tag-id'));
            });

            var params = {
                search: searchQuery,
                category: category,
                level: level,
                tags: tags.join(',')
            };

            window.location.href = '/courses?' + $.param(params);
        }
    });

    // Forum Like Button
    publicWidget.registry.LMSForumLike = publicWidget.Widget.extend({
        selector: '.forum-like-btn',
        events: {
            'click': '_onLikeClick',
        },

        _onLikeClick: function (ev) {
            ev.preventDefault();
            var $btn = $(ev.currentTarget);
            var postId = $btn.data('post-id');
            var replyId = $btn.data('reply-id');
            var url = replyId ? '/my/forum/reply/' + replyId + '/like' : '/my/forum/post/' + postId + '/like';

            ajax.jsonRpc(url, 'call', {})
                .then(function (result) {
                    if (result.success) {
                        $btn.find('.like-count').text(result.like_count);
                        $btn.toggleClass('btn-primary btn-outline-primary');
                    }
                });
        }
    });

    // Progress Bar Animation
    publicWidget.registry.LMSProgressBar = publicWidget.Widget.extend({
        selector: '.lms-progress-bar',
        
        start: function () {
            this._super.apply(this, arguments);
            this._animateProgress();
        },

        _animateProgress: function () {
            var self = this;
            var targetWidth = this.$el.data('progress');
            this.$el.css('width', '0%');
            
            setTimeout(function () {
                self.$el.css('width', targetWidth + '%');
            }, 100);
        }
    });

    // Certificate Download Tracker
    publicWidget.registry.LMSCertificateDownload = publicWidget.Widget.extend({
        selector: '.certificate-download-btn',
        events: {
            'click': '_onDownloadClick',
        },

        _onDownloadClick: function (ev) {
            var $btn = $(ev.currentTarget);
            var certId = $btn.data('cert-id');
            
            // Show downloading message
            $btn.html('<i class="fa fa-spinner fa-spin"></i> Downloading...');
            $btn.prop('disabled', true);
            
            // Re-enable after 2 seconds
            setTimeout(function () {
                $btn.html('<i class="fa fa-download"></i> Download Certificate');
                $btn.prop('disabled', false);
            }, 2000);
        }
    });

    // Auto-save Notes
    publicWidget.registry.LMSLessonNotes = publicWidget.Widget.extend({
        selector: '#lesson-notes',
        
        start: function () {
            this._super.apply(this, arguments);
            this._setupAutoSave();
        },

        _setupAutoSave: function () {
            var self = this;
            this.$el.on('input', _.debounce(function () {
                self._saveNotes();
            }, 2000)); // Auto-save after 2 seconds of inactivity
        },

        _saveNotes: function () {
            var notes = this.$el.val();
            var lessonId = this.$el.data('lesson-id');
            
            ajax.jsonRpc('/my/lesson/' + lessonId + '/save_progress', 'call', {
                progress_data: {
                    notes: notes
                }
            }).then(function () {
                // Show saved indicator
                if (!$('.notes-saved-indicator').length) {
                    $('<small class="text-success notes-saved-indicator">')
                        .text(' ✓ Saved')
                        .insertAfter('#lesson-notes');
                    
                    setTimeout(function () {
                        $('.notes-saved-indicator').fadeOut(function () {
                            $(this).remove();
                        });
                    }, 2000);
                }
            });
        }
    });

    // Enrollment Button
    publicWidget.registry.LMSEnrollButton = publicWidget.Widget.extend({
        selector: '.btn-enroll-course',
        events: {
            'click': '_onEnrollClick',
        },

        _onEnrollClick: function (ev) {
            var $btn = $(ev.currentTarget);
            $btn.html('<i class="fa fa-spinner fa-spin"></i> Enrolling...');
            $btn.prop('disabled', true);
        }
    });

    // Course Curriculum Accordion
    publicWidget.registry.LMSCurriculumAccordion = publicWidget.Widget.extend({
        selector: '.chapter-accordion',
        
        start: function () {
            this._super.apply(this, arguments);
            this._setupAccordion();
        },

        _setupAccordion: function () {
            this.$('.card-header').on('click', function () {
                var $header = $(this);
                var $collapse = $($header.data('target'));
                
                // Toggle icon
                var $icon = $header.find('i.fa');
                if ($collapse.hasClass('show')) {
                    $icon.removeClass('fa-chevron-up').addClass('fa-chevron-down');
                } else {
                    $icon.removeClass('fa-chevron-down').addClass('fa-chevron-up');
                }
            });
        }
    });

    return {
        LMSVideoPlayer: publicWidget.registry.LMSVideoPlayer,
        LMSCourseFilter: publicWidget.registry.LMSCourseFilter,
        LMSForumLike: publicWidget.registry.LMSForumLike,
        LMSProgressBar: publicWidget.registry.LMSProgressBar,
        LMSCertificateDownload: publicWidget.registry.LMSCertificateDownload,
        LMSLessonNotes: publicWidget.registry.LMSLessonNotes,
        LMSEnrollButton: publicWidget.registry.LMSEnrollButton,
        LMSCurriculumAccordion: publicWidget.registry.LMSCurriculumAccordion,
    };
});
