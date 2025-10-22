
from django.contrib import admin
from .models import Gallery, Thread, Post, Comment, PostVote, CommentVote

@admin.register(Gallery)
class GalleryAdmin(admin.ModelAdmin):
    list_display = ('id', 'slug', 'title', 'is_anonymous', 'allow_images', 'created_at')
    search_fields = ('slug', 'title')

@admin.register(Thread)
class ThreadAdmin(admin.ModelAdmin):
    list_display = ('id', 'gallery', 'title', 'author', 'nickname', 'views', 'created_at')
    search_fields = ('title', 'nickname')
    list_filter = ('gallery',)

@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ('id', 'thread', 'author', 'nickname', 'recommend', 'is_op', 'created_at')
    search_fields = ('content', 'nickname')
    list_filter = ('is_op',)

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'post', 'author', 'nickname', 'recommend', 'created_at')
    search_fields = ('content', 'nickname')

@admin.register(PostVote)
class PostVoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'post', 'user', 'value')

@admin.register(CommentVote)
class CommentVoteAdmin(admin.ModelAdmin):
    list_display = ('id', 'comment', 'user', 'value')
