from wtforms import Form
from wtforms import StringField, IntegerField, RadioField, SelectMultipleField, SubmitField
from wtforms import validators
from wtforms.widgets import ListWidget, CheckboxInput

class PedidoForm(Form):
    nombre = StringField("Nombre", [
        validators.DataRequired(message="El campo es requerido")
    ])
    direccion = StringField("Dirección", [
        validators.DataRequired(message="El campo es requerido")
    ])
    telefono = StringField("Teléfono", [
        validators.DataRequired(message="El campo es requerido"),
        validators.Length(min=10, max=10, message="El teléfono debe tener 10 dígitos")
    ])

    
    tamano = RadioField("Tamaño de Pizza", choices=[
        ("Chica", "Chica $40"),
        ("Mediana", "Mediana $80"),
        ("Grande", "Grande $120")
    ], validators=[validators.DataRequired(message="Debe seleccionar un tamaño")])
    
    ingredientes = SelectMultipleField(
        'Ingredientes',
        choices=[('jamon', 'Jamón $10'), ('pina', 'Piña $10'), ('champinones', 'Champiñones $10')],
        widget=ListWidget(prefix_label=False),
        option_widget=CheckboxInput(),
        validators=[validators.DataRequired(message="Debes seleccionar al menos un ingrediente")])
    
    num_pizzas = IntegerField("Número de Pizzas", [
        validators.DataRequired(message="El campo es requerido"),
        validators.NumberRange(min=1, message="Debe ser al menos 1 pizza")
    ])

    dia = IntegerField("Día", [
        validators.NumberRange(min=1, max=31, message="El día debe estar entre 1 y 31")
    ])
    mes = IntegerField("Mes", [
        validators.DataRequired(message="El campo es requerido"),
        validators.NumberRange(min=1, max=12, message="El mes debe estar entre 1 y 12")
    ])