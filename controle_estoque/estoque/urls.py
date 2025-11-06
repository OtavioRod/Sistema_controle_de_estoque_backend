from django.urls import path
from . import views

urlpatterns = [
    path('', views.DashboardView.as_view(), name='dashboard'),

    path('produtos/', views.ProdutoListView.as_view(), name='produto_list'),
    path('produtos/novo/', views.ProdutoCreateView.as_view(), name='produto_create'),
    path('produtos/<int:pk>/editar/', views.ProdutoUpdateView.as_view(), name='produto_update'),
    path('produtos/<int:pk>/excluir/', views.ProdutoDeleteView.as_view(), name='produto_delete'),

    path('categorias/', views.CategoriaListView.as_view(), name='categoria_list'),
    path('categorias/novo/', views.CategoriaCreateView.as_view(), name='categoria_create'),
    path('categorias/<int:pk>/editar/', views.CategoriaUpdateView.as_view(), name='categoria_update'),
    path('categorias/<int:pk>/excluir/', views.CategoriaDeleteView.as_view(), name='categoria_delete'),

    path('movimentos/', views.MovimentoListView.as_view(), name='movimento_list'),
    path('movimentos/novo/', views.MovimentoCreateView.as_view(), name='movimento_create'),
    path('movimentos/<int:pk>/editar/', views.MovimentoUpdateView.as_view(), name='movimento_update'),
    path('movimentos/<int:pk>/excluir/', views.MovimentoDeleteView.as_view(), name='movimento_delete'),
]
