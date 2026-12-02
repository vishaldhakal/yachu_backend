from bs4 import BeautifulSoup
from django.utils.safestring import mark_safe
from rest_framework import serializers

from about.models import Franchise

from .models import Author, Category, Event, Post, Tag


class HTMLField(serializers.CharField):
    def to_representation(self, value):
        return str(BeautifulSoup(value, "html.parser"))

    def to_internal_value(self, data):
        return data


class AuthorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Author
        fields = "__all__"


class CategorySmallSerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("category_name",)


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"
        depth = 2


class TagSmallSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("tag_name",)


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = "__all__"
        depth = 2


class PostSerializer(serializers.ModelSerializer):
    blog_content = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = "__all__"
        depth = 2
        ordering = ["-created_at"]

    def get_blog_content(self, obj):
        html_string = obj.blog_content
        soup = BeautifulSoup(html_string, "html.parser")
        toc_div = soup.find("div", class_="mce-toc")
        if toc_div is not None:
            toc_div.extract()
        updated_html_string = str(soup)
        return mark_safe(updated_html_string)


class PostCreateSerializer(serializers.ModelSerializer):
    franchise = serializers.SlugRelatedField(
        slug_field="slug",
        queryset=Franchise.objects.all(),
        required=False,
        allow_null=True,
    )
    tags = serializers.CharField(required=False, allow_blank=True)
    category = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    author = serializers.PrimaryKeyRelatedField(
        queryset=Author.objects.all(), required=False, allow_null=True
    )

    def to_internal_value(self, data):
        if hasattr(data, "copy"):
            data = data.copy()
        else:
            data = dict(data)
        if data.get("franchise") in ("", None):
            data["franchise"] = None
        if data.get("category") in ("", None):
            data["category"] = None
        return super().to_internal_value(data)

    class Meta:
        model = Post
        fields = [
            "id",
            "franchise",
            "title",
            "blog_duration_to_read",
            "category",
            "blog_content",
            "tags",
            "author",
            "meta_title",
            "meta_description",
            "slug",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "slug", "created_at", "updated_at"]

    def _resolve_tags(self, tags_value):
        if not tags_value:
            return []
        tag_names = [name.strip() for name in tags_value.split(",") if name.strip()]
        tags = []
        for name in tag_names:
            tag, _ = Tag.objects.get_or_create(tag_name=name)
            tags.append(tag)
        return tags

    def _resolve_category(self, category_name):
        if not category_name:
            return None
        name = category_name.strip()
        if not name:
            return None
        category, _ = Category.objects.get_or_create(category_name=name)
        return category

    def create(self, validated_data):
        tags_value = validated_data.pop("tags", "")
        category_name = validated_data.pop("category", None)
        validated_data["category"] = self._resolve_category(category_name)
        post = Post.objects.create(**validated_data)
        post.tags.set(self._resolve_tags(tags_value))
        return post

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["tags"] = [tag.tag_name for tag in instance.tags.all()]
        data["category"] = (
            instance.category.category_name if instance.category else None
        )
        return data


class PostSmallSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        exclude = ["blog_content"]
        depth = 1
        ordering = ["-created_at"]


class PostSlugSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = ("slug",)
        depth = 1


class EventSerializer(serializers.ModelSerializer):
    event_description = HTMLField()

    class Meta:
        model = Event
        fields = "__all__"
        depth = 2
        ordering = ["-event_date"]
