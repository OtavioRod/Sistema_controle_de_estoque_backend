from django.contrib import messages
from django.db import transaction
from django.db import models
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, CreateView, UpdateView, DeleteView
from django.contrib.messages.views import SuccessMessageMixin

from .models import Produto, MovimentoEstoque, Estoque, Categoria
from .forms import ProdutoForm, MovimentoForm, CategoriaForm

class DashboardView(TemplateView):
    template_name = "estoque/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['total_produtos'] = Produto.objects.count()
        ctx['total_unidades'] = Estoque.objects.aggregate(total=models.Sum('quantidade'))['total'] or 0
        ctx['baixo_estoque'] = Estoque.objects.filter(quantidade__lte=5).select_related('produto')[:10]
        ctx['ultimas_movimentacoes'] = MovimentoEstoque.objects.select_related('produto','usuario','fornecedor')[:10]
        return ctx

class ProdutoListView(ListView):
    model = Produto
    template_name = "estoque/produto_list.html"
    context_object_name = "produtos"
    paginate_by = 25

class ProdutoCreateView(SuccessMessageMixin, CreateView):
    model = Produto
    form_class = ProdutoForm
    template_name = "estoque/produto_form.html"
    success_url = reverse_lazy('produto_list')
    success_message = "Produto criado com sucesso."

class ProdutoUpdateView(SuccessMessageMixin, UpdateView):
    model = Produto
    form_class = ProdutoForm
    template_name = "estoque/produto_form.html"
    success_url = reverse_lazy('produto_list')
    success_message = "Produto atualizado com sucesso."

class ProdutoDeleteView(DeleteView):
    model = Produto
    template_name = "estoque/produto_confirm_delete.html"
    success_url = reverse_lazy('produto_list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Produto excluído com sucesso.")
        return super().delete(request, *args, **kwargs)

class CategoriaListView(ListView):
    model = Categoria
    template_name = "estoque/categoria_list.html"
    context_object_name = "categorias"
    paginate_by = 25

class CategoriaCreateView(SuccessMessageMixin, CreateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = "estoque/categoria_form.html"
    success_url = reverse_lazy('categoria_list')
    success_message = "Categoria criada com sucesso."

class CategoriaUpdateView(SuccessMessageMixin, UpdateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = "estoque/categoria_form.html"
    success_url = reverse_lazy('categoria_list')
    success_message = "Categoria atualizada com sucesso."

class CategoriaDeleteView(DeleteView):
    model = Categoria
    template_name = "estoque/categoria_confirm_delete.html"
    success_url = reverse_lazy('categoria_list')
    def delete(self, request, *args, **kwargs):
        messages.success(request, "Categoria excluída com sucesso.")
        return super().delete(request, *args, **kwargs)

class MovimentoListView(ListView):
    model = MovimentoEstoque
    template_name = "estoque/movimento_list.html"
    context_object_name = "movimentos"
    paginate_by = 25

class MovimentoCreateView(SuccessMessageMixin, CreateView):
    model = MovimentoEstoque
    form_class = MovimentoForm
    template_name = "estoque/movimento_form.html"
    success_url = reverse_lazy('movimento_list')
    success_message = "Movimento registrado com sucesso."

    def form_valid(self, form):
        try:
            return super().form_valid(form)
        except ValueError as e:
            form.add_error(None, str(e))
            return self.form_invalid(form)

class MovimentoUpdateView(SuccessMessageMixin, UpdateView):
    model = MovimentoEstoque
    form_class = MovimentoForm
    template_name = "estoque/movimento_form.html"
    success_url = reverse_lazy('movimento_list')
    success_message = "Movimento atualizado com sucesso."

    def form_valid(self, form):
        novo_obj = form.save(commit=False)
        antigo_obj = self.get_object()
        with transaction.atomic():
            estoque_antigo, _ = Estoque.objects.select_for_update().get_or_create(produto=antigo_obj.produto)
            if antigo_obj.tipo_movimento == MovimentoEstoque.TIPO_ENTRADA:
                estoque_antigo.quantidade -= int(antigo_obj.quantidade)
            else:
                estoque_antigo.quantidade += int(antigo_obj.quantidade)
            if estoque_antigo.quantidade < 0:
                form.add_error(None, "Não foi possível reverter o movimento antigo (resultaria em estoque negativo).")
                return self.form_invalid(form)
            estoque_antigo.save()

            estoque_novo, _ = Estoque.objects.select_for_update().get_or_create(produto=novo_obj.produto)
            if novo_obj.tipo_movimento == MovimentoEstoque.TIPO_ENTRADA:
                estoque_novo.quantidade += int(novo_obj.quantidade)
            else:
                if estoque_novo.quantidade < int(novo_obj.quantidade):
                    form.add_error(None, "Estoque insuficiente para a nova saída.")
                    return self.form_invalid(form)
                estoque_novo.quantidade -= int(novo_obj.quantidade)
            estoque_novo.save()

            novo_obj.save()
        messages.success(self.request, self.success_message)
        return redirect(self.success_url)

class MovimentoDeleteView(DeleteView):
    model = MovimentoEstoque
    template_name = "estoque/movimento_confirm_delete.html"
    success_url = reverse_lazy('movimento_list')

    def delete(self, request, *args, **kwargs):
        obj = self.get_object()
        with transaction.atomic():
            estoque, _ = Estoque.objects.select_for_update().get_or_create(produto=obj.produto)
            if obj.tipo_movimento == MovimentoEstoque.TIPO_ENTRADA:
                estoque.quantidade -= int(obj.quantidade)
            else:
                estoque.quantidade += int(obj.quantidade)
            if estoque.quantidade < 0:
                messages.error(request, "Não foi possível excluir: reverter causaria estoque negativo.")
                return redirect(self.success_url)
            estoque.save()
            obj.delete()
        messages.success(request, "Movimento excluído e estoque ajustado.")
        return redirect(self.success_url)
