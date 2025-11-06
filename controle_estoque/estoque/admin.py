from django.contrib import admin
from .models import Categoria, Fornecedor, Usuario, Produto, Estoque, MovimentoEstoque

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('id','nome')

@admin.register(Fornecedor)
class FornecedorAdmin(admin.ModelAdmin):
    list_display = ('id','nome','contato')

@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('id','nome','email')

@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ('id','nome','categoria','preco_unitario')

@admin.register(Estoque)
class EstoqueAdmin(admin.ModelAdmin):
    list_display = ('produto','quantidade')

@admin.register(MovimentoEstoque)
class MovimentoAdmin(admin.ModelAdmin):
    list_display = ('id','produto','tipo_movimento','quantidade','usuario','fornecedor','created_at')
