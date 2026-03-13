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


def calcular_precio_pizza(tamano, ingredientes, cantidad):

    precios = {
    "Chica":40,
    "Mediana":80,
    "Grande":120
    }

    precio_ingredientes = len(ingredientes) * 10

    return (precios.get(tamano,0) + precio_ingredientes) * cantidad


@app.route("/", methods=["GET","POST"])
@app.route("/agregar", methods=["GET","POST"])
def ordenar_pizza():

    pedido_form = forms.PedidoForm(request.form)

    pizzas = []

    if os.path.exists("pizzas.txt"):

        with open("pizzas.txt","r") as file:

            for line in file.readlines():

                data = line.strip().split(",")

                ingredientes = data[4].replace("|",", ")

                pizzas.append([
                data[3],
                ingredientes,
                data[5],
                data[6]
                ])

    if request.method == "POST" and pedido_form.validate():

        nombre = pedido_form.nombre.data
        direccion = pedido_form.direccion.data
        telefono = pedido_form.telefono.data
        tamano = pedido_form.tamano.data
        ingredientes = pedido_form.ingredientes.data
        num_pizzas = pedido_form.num_pizzas.data

        subtotal = calcular_precio_pizza(tamano,ingredientes,num_pizzas)

        with open("pizzas.txt","a") as file:

            file.write(
            f"{nombre},{direccion},{telefono},{tamano},{'|'.join(ingredientes)},{num_pizzas},{subtotal}\n"
            )

        flash("Pizza agregada")

        return redirect(url_for("ordenar_pizza"))


    hoy = datetime.now().date()

    ventas_dia = Pedido.query.filter(
    db.func.date(Pedido.fecha_pedido)==hoy
    ).all()

    total_dia = sum(p.total for p in ventas_dia)

    return render_template(
    "index.html",
    form=pedido_form,
    pizzas=pizzas,
    ventas_dia=ventas_dia,
    total_dia=total_dia
    )


@app.route("/quitar", methods=["POST"])
def quitar():

    if os.path.exists("pizzas.txt"):

        with open("pizzas.txt","r") as file:

            pizzas = file.readlines()

        if pizzas:

            pizzas.pop()

            with open("pizzas.txt","w") as file:

                file.writelines(pizzas)

    return redirect(url_for("ordenar_pizza"))


@app.route("/terminar", methods=["POST"])
def terminar():

    total = 0

    cliente = {}

    if os.path.exists("pizzas.txt"):

        with open("pizzas.txt","r") as file:

            pizzas = file.readlines()

        for pizza in pizzas:

            datos = pizza.strip().split(",")

            nombre,direccion,telefono,_,_,_,subtotal = datos

            cliente = {
            "nombre":nombre,
            "direccion":direccion,
            "telefono":telefono
            }

            total += float(subtotal)

        os.remove("pizzas.txt")

        pedido = Pedido(

        nombre = cliente["nombre"],
        direccion = cliente["direccion"],
        telefono = cliente["telefono"],
        fecha_pedido = datetime.now(),
        total = total

        )

        db.session.add(pedido)
        db.session.commit()

        flash(f"Pedido terminado total ${total}")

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


if __name__ == "__main__":

    db.init_app(app)

    with app.app_context():

        db.create_all()

    app.run(debug=True,port=5001)