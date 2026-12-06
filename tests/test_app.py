
import os
import unittest

# Configura um banco exclusivo para os testes
os.environ["DATABASE_URL"] = "sqlite:///testes_ong.db"

from app import app, db, Usuario, Animal


class TesteOngDoAmor(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        app.config["TESTING"] = True
        cls.contexto = app.app_context()
        cls.contexto.push()
        db.drop_all()
        db.create_all()

    @classmethod
    def tearDownClass(cls):
        db.session.remove()
        db.drop_all()
        cls.contexto.pop()

    def setUp(self):
        db.session.remove()
        db.drop_all()
        db.create_all()

        usuario = Usuario(
            nome="Usuario de Teste",
            email="teste@ong.com",
            perfil="diretor"
        )
        usuario.definir_senha("senha123")
        db.session.add(usuario)
        db.session.commit()

        self.cliente = app.test_client()

    def test_pagina_inicial_redireciona_para_login(self):
        resposta = self.cliente.get("/")
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login", resposta.location)

    def test_painel_exige_login(self):
        resposta = self.cliente.get("/painel")
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/login", resposta.location)

    def test_login_com_dados_validos(self):
        resposta = self.cliente.post(
            "/login",
            data={
                "email": "teste@ong.com",
                "senha": "senha123"
            }
        )
        self.assertEqual(resposta.status_code, 302)
        self.assertIn("/painel", resposta.location)

    def test_cadastro_rejeita_nome_com_uma_letra(self):
        self.cliente.post(
            "/login",
            data={
                "email": "teste@ong.com",
                "senha": "senha123"
            }
        )

        resposta = self.cliente.post(
            "/animais/novo",
            data={
                "nome": "J",
                "especie": "Gato",
                "sexo": "Macho",
                "porte": "Pequeno",
                "status": "Disponível"
            }
        )

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Animal.query.count(), 0)

    def test_cadastro_aceita_nome_valido(self):
        self.cliente.post(
            "/login",
            data={
                "email": "teste@ong.com",
                "senha": "senha123"
            }
        )

        resposta = self.cliente.post(
            "/animais/novo",
            data={
                "nome": "Luna",
                "especie": "Gato",
                "sexo": "Fêmea",
                "porte": "Pequeno",
                "status": "Disponível"
            }
        )

        self.assertEqual(resposta.status_code, 302)
        self.assertEqual(Animal.query.count(), 1)
        self.assertEqual(Animal.query.first().nome, "Luna")


if __name__ == "__main__":
    unittest.main()
