"""
main.py

Ponto de entrada principal da aplicação. Usa a função de fábrica
`create_app()` para obter uma instância configurada do Flask e inicia
o servidor de desenvolvimento.

Uso:
    python main.py

Antes da primeira execução, lembre-se de aplicar as migrações do banco
de dados (veja o README):

    flask db upgrade

A API ficará disponível em http://127.0.0.1:5000
A documentação OpenAPI interativa (gerada pelo spectree) ficará em:
    * Swagger UI: http://127.0.0.1:5000/apidoc/swagger
    * Redoc:      http://127.0.0.1:5000/apidoc/redoc

Este módulo também é o valor de FLASK_APP usado pelos comandos
`flask db init/migrate/upgrade` do Flask-Migrate, já que `app` é
definido no nível do módulo.
"""

from factory import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
