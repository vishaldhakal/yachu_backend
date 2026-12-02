from bs4 import BeautifulSoup
from rest_framework import filters, generics
from rest_framework.decorators import api_view
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response

from about.models import Franchise

from .models import Author, Category, Post, Tag
from .serializers import (
    AuthorSerializer,
    CategorySerializer,
    PostCreateSerializer,
    PostSerializer,
    PostSlugSerializer,
    PostSmallSerializer,
    TagSerializer,
)


class TagListCreateAPIView(generics.ListCreateAPIView):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer


class TagRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    lookup_field = "id"


class CategoryListCreateAPIView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class CategoryRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    lookup_field = "id"


class AuthorListCreateAPIView(generics.ListCreateAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer

    def get_queryset(self):
        franchise_slug = self.request.query_params.get("franchise")
        if franchise_slug:
            return Author.objects.filter(franchise__slug=franchise_slug)
        return Author.objects.all()

    def create(self, request, *args, **kwargs):
        franchise_slug = request.data.get("franchise")
        if franchise_slug:
            franchise = Franchise.objects.get(slug=franchise_slug)
            request.data["franchise"] = franchise
        return super().create(request, *args, **kwargs)


class AuthorRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    lookup_field = "id"


class CustomPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


class PostListAPIView(generics.ListAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSmallSerializer
    pagination_class = CustomPagination
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        franchise_slug = self.request.query_params.get("franchise")
        if franchise_slug:
            return Post.objects.filter(franchise__slug=franchise_slug)
        return Post.objects.all()


class PostCreateAPIView(generics.CreateAPIView):
    queryset = Post.objects.all()
    serializer_class = PostCreateSerializer

    def get_serializer(self, *args, **kwargs):
        if isinstance(self.request.data, list):
            kwargs["many"] = True
        return super().get_serializer(*args, **kwargs)


class PostRetrieveUpdateDestroyAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Post.objects.all()
    serializer_class = PostSerializer
    lookup_field = "slug"


@api_view(["GET"])
def post_list_slug(request):
    if request.method == "GET":
        posts = Post.objects.all()
        serializer = PostSlugSerializer(posts, many=True)
        return Response(serializer.data)


@api_view(["GET"])
def post_single(request, slug):
    if request.method == "GET":
        posts = Post.objects.get(slug=slug)
        html_string = posts.blog_content
        soup = BeautifulSoup(html_string, "html.parser")
        toc_div = soup.find("div", class_="mce-toc")
        if toc_div is not None:
            toc_div.extract()
        updated_html_string = str(toc_div)
        serializer = PostSerializer(posts)
        return Response({
            "data": serializer.data,
            "toc": updated_html_string,
        })


@api_view(["GET"])
def recent_posts(request):
    if request.method == "GET":
        posts = Post.objects.all()[:5]
        posts_serializer = PostSerializer(posts, many=True)
        return Response({
            "recent_posts": posts_serializer.data,
        })
