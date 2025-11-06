from django import forms
from .models import Produto, MovimentoEstoque, Categoria

class ProdutoForm(forms.ModelForm):
    class Meta:
        model = Produto
        fields = ['nome', 'categoria', 'preco_unitario']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'input'}),
            'categoria': forms.Select(attrs={'class': 'select'}),
            'preco_unitario': forms.NumberInput(attrs={'class': 'input', 'step': '0.01'}),
        }

class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ['nome']
        widgets = {'nome': forms.TextInput(attrs={'class': 'input'})}

class MovimentoForm(forms.ModelForm):
    class Meta:
        model = MovimentoEstoque
        fields = ['produto', 'tipo_movimento', 'quantidade', 'usuario', 'fornecedor']
        widgets = {
            'produto': forms.Select(attrs={'class': 'select'}),
            'tipo_movimento': forms.Select(attrs={'class': 'select'}),
            'quantidade': forms.NumberInput(attrs={'class': 'input', 'min': '1'}),
            'usuario': forms.Select(attrs={'class': 'select'}),
            'fornecedor': forms.Select(attrs={'class': 'select'}),
        }
