from django.db import models, transaction
from django.core.validators import MinValueValidator
from decimal import Decimal

class Categoria(models.Model):
    nome = models.CharField(max_length=50, unique=True)
    def __str__(self): return self.nome

class Fornecedor(models.Model):
    nome = models.CharField(max_length=100)
    contato = models.CharField(max_length=100, blank=True, null=True)
    def __str__(self): return self.nome

class Usuario(models.Model):
    nome = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    senha = models.CharField(max_length=255)
    def __str__(self): return self.nome

class Produto(models.Model):
    nome = models.CharField(max_length=100)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True)
    preco_unitario = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal('0.00'),
                                         validators=[MinValueValidator(Decimal('0.00'))])
    def __str__(self): return self.nome

class Estoque(models.Model):
    produto = models.OneToOneField(Produto, on_delete=models.CASCADE, primary_key=True)
    quantidade = models.IntegerField(default=0)
    def __str__(self): return f"{self.produto.nome} — {self.quantidade}"

class MovimentoEstoque(models.Model):
    TIPO_ENTRADA = 'entrada'
    TIPO_SAIDA = 'saida'
    TIPOS = [
        (TIPO_ENTRADA, 'Entrada'),
        (TIPO_SAIDA, 'Saída'),
    ]

    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name='movimentos')
    tipo_movimento = models.CharField(max_length=10, choices=TIPOS)
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    usuario = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True)
    fornecedor = models.ForeignKey(Fornecedor, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_tipo_movimento_display()} {self.quantidade} x {self.produto.nome} em {self.created_at}"

    def save(self, *args, **kwargs):
        creating = self._state.adding
        with transaction.atomic():
            if creating:
                try:
                    estoque = Estoque.objects.select_for_update().get(produto=self.produto)
                except Estoque.DoesNotExist:
                    if self.tipo_movimento == self.TIPO_SAIDA:
                        raise ValueError('Estoque insuficiente (produto sem estoque).')
                    estoque = Estoque(produto=self.produto, quantidade=0)

                if self.tipo_movimento == self.TIPO_ENTRADA:
                    estoque.quantidade += int(self.quantidade)
                    estoque.save()
                else:
                    if estoque.quantidade < int(self.quantidade):
                        raise ValueError('Estoque insuficiente para realizar a saída.')
                    estoque.quantidade -= int(self.quantidade)
                    estoque.save()
            super().save(*args, **kwargs)
