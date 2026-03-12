from flask import Flask, render_template, request, redirect, url_for, flash
from flask_wtf.csrf import CSRFProtect
from config import DevelopmentConfig
from models import db, Pedido
import forms
from datetime import datetime
import os

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)
csrf = CSRFProtect(app)

@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

def calcular_precio_pizza(tamano, ingredientes, cantidad):
    precios = {"Chica": 40, "Mediana": 80, "Grande": 120}
    precio_ingredientes = sum([10 for _ in ingredientes])
    return (precios.get(tamano, 0) + precio_ingredientes) * cantidad

@app.route("/", methods=["GET", "POST"])
@app.route("/agregar", methods=["GET", "POST"])
def ordenar_pizza():
    pedido_form = forms.PedidoForm(request.form)
    pizzas = []
    cliente_info = {}

    if os.path.exists("pizzas.txt"):
        with open("pizzas.txt", "r") as file:
            for line in file.readlines():
                data = line.strip().split(',')
                if len(data) == 7:
                    cliente_info = {
                        "nombre": data[0],
                        "direccion": data[1],
                        "telefono": data[2]
                    }
                    pizzas.append(data[3:])

    if request.method == "POST" and pedido_form.validate():
        nombre = pedido_form.nombre.data
        direccion = pedido_form.direccion.data
        telefono = pedido_form.telefono.data
        tamano = pedido_form.tamano.data
        ingredientes = pedido_form.ingredientes.data
        num_pizzas = pedido_form.num_pizzas.data
        subtotal = calcular_precio_pizza(tamano, ingredientes, num_pizzas)
        with open("pizzas.txt", "a") as file:
            file.write(f"{nombre},{direccion},{telefono},{tamano},{','.join(ingredientes)},{num_pizzas},{subtotal}\n")
        
        flash("Pizza agregada al pedido", "success")
        return redirect(url_for("ordenar_pizza"))

    return render_template("index.html", form=pedido_form, pizzas=pizzas, cliente_info=cliente_info)


@app.route("/quitar", methods=["POST"])
def quitar_pizza():
    if os.path.exists("pizzas.txt"):
        with open("pizzas.txt", "r") as file:
            pizzas = file.readlines()
        if pizzas:
            pizzas.pop()
            with open("pizzas.txt", "w") as file:
                file.writelines(pizzas)
            flash("Última pizza eliminada del pedido", "success")
    return redirect(url_for("ordenar_pizza"))

@app.route("/terminar", methods=["POST"])
def terminar_pedido():
    total = 0
    cliente_info = {}

    if os.path.exists("pizzas.txt"):
        with open("pizzas.txt", "r") as file:
            pizzas = file.readlines()

        if not pizzas:
            flash("No hay pizzas en el pedido.", "error")
            return redirect(url_for("ordenar_pizza"))

        for pizza in pizzas:
            datos = pizza.strip().split(',')
            if len(datos) == 7:
                nombre, direccion, telefono, _, _, _, subtotal = datos
                cliente_info = {
                    "nombre": nombre,
                    "direccion": direccion,
                    "telefono": telefono
                }
                total += float(subtotal)

        os.remove("pizzas.txt")

        pedido = Pedido(
            nombre=cliente_info["nombre"],
            direccion=cliente_info["direccion"],
            telefono=cliente_info["telefono"],
            fecha_pedido=datetime.now(),
            total=total
        )
        db.session.add(pedido)
        db.session.commit()

        flash(f"Pedido terminado. Total a pagar: ${total}", "success")
        return redirect(url_for("ordenar_pizza"))

    flash("No se pudo terminar el pedido. Verifique los datos.", "error")
    return redirect(url_for("ordenar_pizza"))

@app.route('/buscar', methods=['GET', 'POST'])
def buscar():

    pedidos = []
    form = forms.PedidoForm(request.form)

    if request.method == 'POST':
        tipo_busqueda = request.form.get('tipo_busqueda')
        texto_busqueda = request.form.get('texto_busqueda', '').strip().lower() 

        try:
            if tipo_busqueda == 'dia': 
                if texto_busqueda.isdigit():
                    dia = int(texto_busqueda)
                    pedidos = Pedido.query.filter(db.extract('day', Pedido.fecha_pedido) == dia).all()
                else:
                    flash("Ingrese un número válido para el día.", "warning")

            elif tipo_busqueda == 'mes': 
                if texto_busqueda.isdigit():
                    mes = int(texto_busqueda)
                    pedidos = Pedido.query.filter(db.extract('month', Pedido.fecha_pedido) == mes).all()
                else:
                    flash("Ingrese un número válido para el mes.", "warning")
            

        except Exception as e:
            flash(f"Error en la búsqueda: {str(e)}", "danger")

    return render_template('index.html', form=form, pedidos=pedidos)

if __name__ == '__main__':
    csrf.init_app(app)
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5001)