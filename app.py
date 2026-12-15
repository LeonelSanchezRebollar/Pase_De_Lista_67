from flask import Flask
from datos import inicializar_datos_base
from rutas.publico import bp_publico
from rutas.pase_pin import bp_pin
from rutas.admin import bp_admin
from rutas.admin_acciones import bp_admin_acc

app = Flask(__name__)
app.secret_key = 'clave_secreta_pase_lista_escolar'

inicializar_datos_base()

app.register_blueprint(bp_publico)
app.register_blueprint(bp_pin)
app.register_blueprint(bp_admin)
app.register_blueprint(bp_admin_acc)

if __name__ == '__main__':
    app.run(debug=True)