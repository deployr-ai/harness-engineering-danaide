def encabezado(cliente):
    sesion = cliente.post(
        "/sesion",
        json={"usuario": "agente", "contrasena": "agente-sintetico"},
    )
    assert sesion.status_code == 200
    return {"Authorization": f"Bearer {sesion.json()['token']}"}


def test_r6_rechaza_un_identificador_inexistente(cliente):
    respuesta = cliente.get("/tickets/999999", headers=encabezado(cliente))
    assert respuesta.status_code == 404
    assert respuesta.json() == {"detail": "identificador_inexistente"}


def test_r26_rechaza_un_identificador_mal_formado(cliente):
    headers = encabezado(cliente)
    for segmento in ("abc", "1.5", "0", "-1"):
        respuesta = cliente.get(f"/tickets/{segmento}", headers=headers)
        assert respuesta.status_code == 422, segmento
        assert respuesta.json() == {"detail": "identificador_invalido"}


def test_r5_consulta_un_ticket_existente(cliente):
    sesion = cliente.post(
        "/sesion",
        json={"usuario": "agente", "contrasena": "agente-sintetico"},
    )
    assert sesion.status_code == 200
    headers = {"Authorization": f"Bearer {sesion.json()['token']}"}

    alta = cliente.post(
        "/tickets",
        json={
            "titulo": "Corte de red",
            "cliente": "Cliente Sintetico",
            "descripcion": "Sin enlace",
            "prioridad": "alta",
            "categoria": "software",
        },
        headers=headers,
    )
    assert alta.status_code == 201
    ticket = alta.json()

    consulta = cliente.get(f"/tickets/{ticket['id']}", headers=headers)

    assert consulta.status_code == 200
    assert consulta.json() == ticket
