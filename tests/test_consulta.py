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
